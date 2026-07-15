import { saveBirthDraft } from "../../services/storage";

Page({
  data: {
    date: "",
    time: "",
    dateText: "未选择",
    timeText: "未选择"
  },

  onDateChange(event: WechatMiniprogram.PickerChange) {
    const date = String(event.detail.value);
    this.setData({ date, dateText: date });
  },

  onTimeChange(event: WechatMiniprogram.PickerChange) {
    const time = String(event.detail.value);
    this.setData({ time, timeText: time });
  },

  goNext() {
    const { date, time } = this.data as { date: string; time: string };
    if (!date || !time) {
      wx.showToast({ title: "请选择日期和时间", icon: "none" });
      return;
    }
    saveBirthDraft({ date, time, timeAccuracy: "exact" });
    wx.navigateTo({ url: "/pages/location-select/index" });
  }
});
