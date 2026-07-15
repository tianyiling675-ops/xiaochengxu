import type { BirthDraft, ChartResult, LocationInfo } from "../types/chart";
import {
  ACTIVE_API_TRANSPORT,
  CLOUD_CONTAINER_SERVICE,
  CLOUD_ENV_ID,
  getApiBaseUrls,
  REQUEST_TIMEOUT_MS
} from "../config/api";

interface ApiErrorPayload {
  error?: {
    code: string;
    message: string;
    details?: unknown;
  };
}

interface HealthPayload {
  ok?: boolean;
}

interface ApiResponseLike {
  statusCode: number;
  data: unknown;
}

function responseMessage(response: ApiResponseLike): string {
  const payload = response.data as ApiErrorPayload;
  if (payload && payload.error && payload.error.message) {
    return payload.error.message;
  }
  return `排盘服务返回 ${response.statusCode}`;
}

function requestHealth(baseUrl: string): Promise<void> {
  return new Promise((resolve, reject) => {
    wx.request<HealthPayload | ApiErrorPayload>({
      url: `${baseUrl}/health`,
      method: "GET",
      timeout: 8000,
      success: (response) => {
        if (response.statusCode >= 200 && response.statusCode < 300 && (response.data as HealthPayload).ok) {
          resolve();
          return;
        }
        reject(new Error(responseMessage(response)));
      },
      fail: (error) => {
        const errMsg = error && error.errMsg ? error.errMsg : "health check failed";
        reject(new Error(errMsg));
      }
    });
  });
}

function requestCalculate(baseUrl: string, birth: BirthDraft, location: LocationInfo): Promise<ChartResult> {
  return new Promise((resolve, reject) => {
    wx.request<ChartResult | ApiErrorPayload>({
      url: `${baseUrl}/charts/calculate`,
      method: "POST",
      timeout: REQUEST_TIMEOUT_MS,
      data: {
        birth: {
          date: birth.date,
          time: birth.time,
          timeAccuracy: birth.timeAccuracy
        },
        location
      },
      success: (response) => {
        if (response.statusCode >= 200 && response.statusCode < 300) {
          resolve(response.data as ChartResult);
          return;
        }
        reject(new Error(responseMessage(response)));
      },
      fail: (error) => {
        const errMsg = error && error.errMsg ? error.errMsg : "request failed";
        reject(new Error(errMsg));
      }
    });
  });
}

function callContainer<T>(path: string, method: "GET" | "POST", data?: unknown, timeout = REQUEST_TIMEOUT_MS): Promise<T> {
  type CloudApi = {
    callContainer: (options: {
      config: { env: string };
      path: string;
      method: string;
      header: Record<string, string>;
      data?: unknown;
      timeout?: number;
      success: (response: { statusCode: number; data: unknown }) => void;
      fail: (error: { errMsg?: string }) => void;
    }) => void;
  };

  const cloud = (wx as typeof wx & { cloud?: CloudApi }).cloud;
  if (!cloud) {
    return Promise.reject(new Error("当前基础库不支持云托管调用。"));
  }

  return new Promise((resolve, reject) => {
    cloud.callContainer({
      config: { env: CLOUD_ENV_ID },
      path,
      method,
      header: {
        "X-WX-SERVICE": CLOUD_CONTAINER_SERVICE,
        "content-type": "application/json"
      },
      data,
      timeout,
      success: (response) => {
        if (response.statusCode >= 200 && response.statusCode < 300) {
          resolve(response.data as T);
          return;
        }
        reject(new Error(responseMessage(response)));
      },
      fail: (error) => {
        reject(new Error(error && error.errMsg ? error.errMsg : "cloud container request failed"));
      }
    });
  });
}

function calculateWithCloudContainer(birth: BirthDraft, location: LocationInfo): Promise<ChartResult> {
  return callContainer<HealthPayload>("/api/v1/health", "GET", undefined, 10000)
    .then((health) => {
      if (!health.ok) {
        throw new Error("云托管服务健康检查失败。");
      }
      return callContainer<ChartResult>("/api/v1/charts/calculate", "POST", {
        birth: {
          date: birth.date,
          time: birth.time,
          timeAccuracy: birth.timeAccuracy
        },
        location
      });
    });
}

export function calculateChart(birth: BirthDraft, location: LocationInfo): Promise<ChartResult> {
  if (ACTIVE_API_TRANSPORT === "cloud-container") {
    return calculateWithCloudContainer(birth, location).catch((error) => {
      const detail = error instanceof Error ? error.message : "";
      if (detail.indexOf("timeout") >= 0) {
        throw new Error("云托管排盘服务响应超时，请稍后重试。");
      }
      throw new Error(detail || "无法连接云托管排盘服务。");
    });
  }

  const baseUrls = getApiBaseUrls();
  let lastError: Error | null = null;

  function tryRequest(index: number): Promise<ChartResult> {
    const baseUrl = baseUrls[index];
    if (!baseUrl) {
      return Promise.reject(lastError || new Error("无法连接排盘服务。"));
    }
    return requestHealth(baseUrl)
      .then(() => requestCalculate(baseUrl, birth, location))
      .catch((error) => {
        lastError = error instanceof Error ? error : new Error("request failed");
        console.warn("[chart-api] request failed", { baseUrl, message: lastError.message });
        return tryRequest(index + 1);
      });
  }

  return tryRequest(0).catch(() => {
    const detail = lastError && lastError.message ? lastError.message : "";
    if (detail.indexOf("502") >= 0 || detail.indexOf("timeout") >= 0) {
      throw new Error("排盘服务连接不稳定，请重启本地后端后重试。");
    }
    throw new Error(detail || "无法连接排盘服务。");
  });
}
