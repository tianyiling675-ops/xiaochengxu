import type { ChartResult } from "../../types/chart";

type TransitSummary = NonNullable<ChartResult["transits"]>;
type TransitPoint = TransitSummary["planets"][number];

interface TransitRow extends TransitPoint {
  nameText: string;
  positionText: string;
  statusText: string;
  houseFromLagnaText: string;
  houseFromMoonText: string;
}

Component({
  properties: {
    transits: {
      type: Object,
      value: null
    }
  },
  observers: {
    transits(transits: TransitSummary | null) {
      const planets = transits ? transits.planets : [];
      this.setData({
        calculatedAt: transits ? transits.calculatedAt : "—",
        rows: planets.map((planet) => ({
          ...planet,
          nameText: `${planet.nameZh} ${planet.id}`,
          positionText: `${planet.signZh || planet.sign} · ${planet.degreeText || "—"}`,
          statusText: planet.retrograde ? "逆行" : "顺行",
          houseFromLagnaText: planet.houseFromLagna ? String(planet.houseFromLagna) : "—",
          houseFromMoonText: planet.houseFromMoon ? String(planet.houseFromMoon) : "—"
        }))
      });
    }
  },
  data: {
    calculatedAt: "—",
    rows: [] as TransitRow[]
  }
});
