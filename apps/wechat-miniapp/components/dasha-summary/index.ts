Component({
  properties: {
    dashas: {
      type: Object,
      value: null
    }
  },
  observers: {
    dashas(dashas: {
      currentMahadasha?: { lord: string; start: string; end: string };
      currentAntardasha?: { lord: string; start: string; end: string };
    } | null) {
      const maha = dashas ? dashas.currentMahadasha : null;
      const antar = dashas ? dashas.currentAntardasha : null;
      this.setData({
        mahadashaText: maha ? `${maha.lord} ${maha.start} ~ ${maha.end}` : "—",
        antardashaText: antar ? `${antar.lord} ${antar.start} ~ ${antar.end}` : "—"
      });
    }
  },
  data: {
    mahadashaText: "—",
    antardashaText: "—"
  }
});
