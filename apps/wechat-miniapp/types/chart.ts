export interface LocationAnchor {
  anchorId: string;
  label: string;
  displayLabel: string;
  latitude: number;
  longitude: number;
  precisionLevel: "city_center" | "city_anchor";
  coordinateSource: "amap_district_center" | "manual_anchor";
}

export interface LocationCatalogItem {
  provinceName: string;
  provinceAdcode: string;
  cityName: string;
  cityAdcode: string;
  timezoneId: string;
  anchors: LocationAnchor[];
}

export interface LocationCatalog {
  version: string;
  items: LocationCatalogItem[];
}

export interface BirthDraft {
  date: string;
  time: string;
  timeAccuracy: "exact";
}

export interface LocationInfo {
  provinceName: string;
  cityName: string;
  cityAdcode: string;
  anchorId: string;
  anchorLabel: string;
  displayLabel: string;
  latitude: number;
  longitude: number;
  timezoneId: string;
  precisionLevel: "city_center" | "city_anchor";
  coordinateSource: "amap_district_center" | "manual_anchor";
}

export interface ChartPoint {
  id: string;
  nameZh: string;
  nameEn: string;
  sign: string;
  signZh?: string;
  signIndex: number;
  longitude: number;
  degreeInSign: number;
  degreeText: string;
  house?: number;
  retrograde?: boolean;
  nakshatra?: {
    name: string;
    pada: number;
    lord?: string;
  };
}

export interface HouseInfo {
  house: number;
  sign: string;
  signZh?: string;
  signIndex: number;
  occupants: string[];
}

export interface ChartResult {
  chartId: string;
  birth: {
    inputDate: string;
    inputTime: string;
    timeAccuracy: "exact";
  };
  location: LocationInfo;
  calculationSettings: Record<string, string>;
  lagna: ChartPoint | null;
  planets: ChartPoint[];
  houses: HouseInfo[];
  dashas: {
    currentMahadasha?: { lord: string; start: string; end: string };
    currentAntardasha?: { lord: string; start: string; end: string };
  } | null;
  transits: {
    calculatedAt: string;
    planets: Array<{
      id: string;
      nameZh: string;
      sign: string;
      signZh?: string;
      longitude?: number;
      degreeText?: string;
      houseFromLagna?: number;
      houseFromMoon?: number;
      retrograde?: boolean;
    }>;
  } | null;
  validations: Record<string, boolean | number | null>;
  warnings: string[];
}
