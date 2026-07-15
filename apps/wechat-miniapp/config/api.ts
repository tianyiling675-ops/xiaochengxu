export type ApiEnvironment = "devtools" | "device" | "production";
export type ApiTransport = "request" | "cloud-container";

export const ACTIVE_API_ENV: ApiEnvironment = "production";
export const ACTIVE_API_TRANSPORT: ApiTransport = "cloud-container";

export const CLOUD_ENV_ID = "cloud1-d1gy4lawxfafffe9a";
export const CLOUD_CONTAINER_SERVICE = "vedic-chart-api";

export const API_BASE_URLS: Record<ApiEnvironment, string> = {
  devtools: "http://127.0.0.1:8000/api/v1",
  device: "http://10.230.97.132:8000/api/v1",
  production: "https://api.example.com/api/v1"
};

export const API_BASE_URL = API_BASE_URLS[ACTIVE_API_ENV];
export const REQUEST_TIMEOUT_MS = 120000;

function isDevtoolsRuntime(): boolean {
  const wxRuntime = wx as unknown as {
    getDeviceInfo?: () => { platform?: string };
    getSystemInfoSync?: () => { platform?: string };
  };
  try {
    const deviceInfo = wxRuntime.getDeviceInfo ? wxRuntime.getDeviceInfo() : null;
    if (deviceInfo && deviceInfo.platform) {
      return deviceInfo.platform === "devtools";
    }
  } catch (_) {
    // Ignore runtime feature differences across base library versions.
  }
  try {
    const systemInfo = wxRuntime.getSystemInfoSync ? wxRuntime.getSystemInfoSync() : null;
    return systemInfo ? systemInfo.platform === "devtools" : false;
  } catch (_) {
    return false;
  }
}

export function getApiBaseUrls(): string[] {
  if (ACTIVE_API_ENV === "production") {
    return [API_BASE_URLS.production];
  }
  if (isDevtoolsRuntime() || ACTIVE_API_ENV === "devtools") {
    return [API_BASE_URLS.devtools];
  }
  return [API_BASE_URL];
}
