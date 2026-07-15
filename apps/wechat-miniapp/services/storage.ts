import type { BirthDraft, ChartResult } from "../types/chart";

const BIRTH_KEY = "vedic_birth_draft";
const RESULT_KEY = "vedic_last_chart_result";

export function saveBirthDraft(birth: BirthDraft): void {
  wx.setStorageSync(BIRTH_KEY, birth);
}

export function getBirthDraft(): BirthDraft | null {
  return wx.getStorageSync(BIRTH_KEY) || null;
}

export function saveChartResult(result: ChartResult): void {
  wx.setStorageSync(RESULT_KEY, result);
}

export function getChartResult(): ChartResult | null {
  return wx.getStorageSync(RESULT_KEY) || null;
}

export function clearChartResult(): void {
  wx.removeStorageSync(RESULT_KEY);
}
