import { clearChartResult, getChartResult } from "../../services/storage";
import type { ChartResult } from "../../types/chart";

function boolText(value: unknown): string {
  if (typeof value === "boolean") {
    return value ? "通过" : "未通过";
  }
  if (value === null || value === undefined) {
    return "—";
  }
  return String(value);
}

Page({
  data: {
    result: null as ChartResult | null,
    lagnaPositionText: "—",
    lagnaNakshatraText: "—",
    hasWarnings: false,
    validationRows: [] as Array<{ label: string; value: string }>
  },

  onLoad() {
    const result = getChartResult();
    const lagna = result ? result.lagna : null;
    const nakshatra = lagna ? lagna.nakshatra : null;
    this.setData({
      result,
      lagnaPositionText: lagna ? `${lagna.signZh || lagna.sign} ${lagna.degreeText}` : "—",
      lagnaNakshatraText: nakshatra ? `${nakshatra.name} Pada ${nakshatra.pada}` : "—",
      hasWarnings: Boolean(result && result.warnings && result.warnings.length),
      validationRows: result
        ? Object.keys(result.validations).map((key) => ({
            label: key,
            value: boolText(result.validations[key])
          }))
        : []
    });
  },

  clearResult() {
    clearChartResult();
    this.setData({
      result: null,
      lagnaPositionText: "—",
      lagnaNakshatraText: "—",
      hasWarnings: false,
      validationRows: []
    });
  }
});
