Component({
  properties: {
    settings: {
      type: Object,
      value: {}
    }
  },
  observers: {
    settings(settings: Record<string, string>) {
      const labels: Record<string, string> = {
        zodiac: "Zodiac",
        ayanamsa: "Ayanamsa",
        nodeMode: "Node",
        houseMode: "House",
        engine: "Engine",
        ephemeris: "Ephemeris",
        dashaSource: "Dasha",
        calculatorCommit: "Commit",
        calculatedAt: "Calculated At"
      };
      this.setData({
        rows: Object.keys(labels)
          .filter((key) => settings && settings[key])
          .map((key) => ({ label: labels[key], value: settings[key] }))
      });
    }
  },
  data: {
    rows: [] as Array<{ label: string; value: string }>
  }
});
