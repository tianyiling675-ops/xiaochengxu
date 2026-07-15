Component({
  properties: {
    houses: {
      type: Array,
      value: []
    }
  },
  observers: {
    houses(houses: Array<{ house: number; sign: string; signZh?: string; occupants: string[] }>) {
      this.setData({
        rows: (houses || []).map((house) => ({
          ...house,
          signText: house.signZh || house.sign,
          occupantsText: house.occupants && house.occupants.length ? house.occupants.join(", ") : "—"
        }))
      });
    }
  },
  data: {
    rows: [] as Array<{ house: number; sign: string; signText: string; occupantsText: string }>
  }
});
