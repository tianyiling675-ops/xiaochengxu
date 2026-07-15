import { calculateChart } from "../../services/api";
import { getBirthDraft, saveChartResult } from "../../services/storage";
import catalog from "../../data/location_catalog";
import type { LocationCatalog, LocationCatalogItem, LocationInfo } from "../../types/chart";

const locationCatalog = catalog as LocationCatalog;

function uniq(values: string[]): string[] {
  return Array.from(new Set(values));
}

Page({
  data: {
    provinceNames: [] as string[],
    cityNames: [] as string[],
    anchorLabels: [] as string[],
    provinceIndex: 0,
    cityIndex: 0,
    anchorIndex: 0,
    selectedProvince: "",
    selectedCityName: "",
    selectedAnchorLabel: "",
    selectedProvinceText: "请选择",
    selectedCityText: "请选择",
    selectedAnchorText: "请选择",
    cityCount: locationCatalog.items.length,
    submitLabel: "生成排盘",
    loading: false
  },

  onLoad() {
    const provinceNames = uniq(locationCatalog.items.map((item) => item.provinceName));
    this.setData({ provinceNames });
    this.refreshSelection(0, 0, 0);
  },

  citiesForProvince(provinceName: string): LocationCatalogItem[] {
    return locationCatalog.items.filter((item) => item.provinceName === provinceName);
  },

  currentCity(): LocationCatalogItem {
    const provinceNames = this.data.provinceNames as string[];
    const province = provinceNames[this.data.provinceIndex as number];
    return this.citiesForProvince(province)[this.data.cityIndex as number];
  },

  refreshSelection(provinceIndex: number, cityIndex: number, anchorIndex: number) {
    const provinceNames = this.data.provinceNames as string[];
    const selectedProvince = provinceNames[provinceIndex] || "";
    const cities = this.citiesForProvince(selectedProvince);
    const city = cities[cityIndex] || cities[0];
    const anchors = city ? city.anchors : [];
    const anchor = anchors[anchorIndex] || anchors[0];
    this.setData({
      provinceIndex,
      cityIndex,
      anchorIndex,
      cityNames: cities.map((item) => item.cityName),
      anchorLabels: anchors.map((item) => item.displayLabel),
      selectedProvince,
      selectedCityName: city ? city.cityName : "",
      selectedAnchorLabel: anchor ? anchor.displayLabel : "",
      selectedProvinceText: selectedProvince || "请选择",
      selectedCityText: city ? city.cityName : "请选择",
      selectedAnchorText: anchor ? anchor.displayLabel : "请选择"
    });
  },

  onProvinceChange(event: WechatMiniprogram.PickerChange) {
    this.refreshSelection(Number(event.detail.value), 0, 0);
  },

  onCityChange(event: WechatMiniprogram.PickerChange) {
    this.refreshSelection(this.data.provinceIndex as number, Number(event.detail.value), 0);
  },

  onAnchorChange(event: WechatMiniprogram.PickerChange) {
    this.refreshSelection(this.data.provinceIndex as number, this.data.cityIndex as number, Number(event.detail.value));
  },

  selectedLocation(): LocationInfo {
    const city = this.currentCity();
    const anchor = city.anchors[this.data.anchorIndex as number];
    return {
      provinceName: city.provinceName,
      cityName: city.cityName,
      cityAdcode: city.cityAdcode,
      anchorId: anchor.anchorId,
      anchorLabel: anchor.label,
      displayLabel: anchor.displayLabel,
      latitude: anchor.latitude,
      longitude: anchor.longitude,
      timezoneId: city.timezoneId,
      precisionLevel: anchor.precisionLevel,
      coordinateSource: anchor.coordinateSource
    };
  },

  async submit() {
    if (this.data.loading) {
      return;
    }
    const birth = getBirthDraft();
    if (!birth) {
      wx.showToast({ title: "请先填写出生信息", icon: "none" });
      wx.navigateBack();
      return;
    }
    this.setData({ loading: true, submitLabel: "正在生成排盘" });
    try {
      const result = await calculateChart(birth, this.selectedLocation());
      saveChartResult(result);
      wx.navigateTo({ url: "/pages/chart-result/index" });
    } catch (error) {
      wx.showModal({
        title: "生成失败",
        content: error instanceof Error ? error.message : "排盘失败，请稍后重试。",
        showCancel: false
      });
    } finally {
      this.setData({ loading: false, submitLabel: "生成排盘" });
    }
  }
});
