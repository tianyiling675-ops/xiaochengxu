import type { ChartPoint } from "../../types/chart";

interface PlanetRow extends ChartPoint {
  positionText: string;
  statusText: string;
  houseText: string;
  nakshatraText: string;
  padaText: string;
}

Component({
  properties: {
    planets: {
      type: Array,
      value: []
    }
  },
  observers: {
    planets(planets: ChartPoint[]) {
      this.setData({
        rows: (planets || []).map((planet) => ({
          ...planet,
          positionText: `${planet.signZh || planet.sign} · ${planet.degreeText || "—"}`,
          statusText: planet.retrograde ? "逆行" : "顺行",
          houseText: planet.house ? String(planet.house) : "—",
          nakshatraText: planet.nakshatra ? planet.nakshatra.name : "—",
          padaText: planet.nakshatra && planet.nakshatra.pada ? String(planet.nakshatra.pada) : "—"
        }))
      });
    }
  },
  data: {
    rows: [] as PlanetRow[]
  }
});
