
var mozambique = ee.FeatureCollection("projects/ee-noveraazka0/assets/study_area");



var mozambique = ee.FeatureCollection('USDOS/LSIB_SIMPLE/2017')
  .filter(ee.Filter.eq('country_co', 'MZ'));

var nppCol = ee.ImageCollection('MODIS/061/MOD17A3HGF')
  .filterDate('2025-01-01', '2025-12-31')
  .select('Npp');
var npp = nppCol.mean().clip(mozambique);

var worldcover = ee.ImageCollection("ESA/WorldCover/v200")
  .select('Map')          // band with class codes
  .filter(mozambique);
var croplandMask = worldcover.select(40);  // class 40 = cropland


//  Soil salinity (S) using NDSI from Sentinel‑2 (2025 median composite)
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(mozambique)
  .filterDate('2025-01-01', '2025-12-31')
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
  .median();
var green = s2.select('B3');
var swir1 = s2.select('B11');
var ndsi = green.subtract(swir1).divide(green.add(swir1)).rename('NDSI');
var S = ndsi;

// Soil erosion (E) using RUSLE - computed on-the-fly
// Rainfall Erosivity Factor (R) using CHIRPS
var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY')
  .filterDate('2025-01-01', '2025-12-31')
  .select('precipitation')
  .sum()
  .clip(mozambique);
var R_factor = chirps.multiply(0.5).rename('R_factor');

// Soil Erodibility Factor (K) from OpenLandMap
var soilTexture = ee.Image('OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02')
  .select('b0')
  .clip(mozambique);
var K_values = ee.Image.constant([
  0.05, 0.12, 0.20, 0.38, 0.48, 0.45,
  0.32, 0.34, 0.40, 0.28, 0.30, 0.25
]);
var K_factor = K_values.arrayGet(soilTexture.subtract(1).toInt()).rename('K_factor');

// Topographic Factor (LS) from SRTM
var dem = ee.Image('USGS/SRTMGL1_003').clip(mozambique);
var slope = ee.Terrain.slope(dem);
var slopeRad = slope.multiply(Math.PI / 180);
var LS_factor = ee.Terrain.slope(dem).sin()
  .multiply(30).divide(22.13).pow(0.4)
  .multiply(slopeRad.sin().divide(0.0896).pow(1.3))
  .rename('LS_factor');

// Cover Management Factor (C) from MODIS NDVI
var ndvi = ee.ImageCollection('MODIS/061/MOD13A1')
  .filterDate('2025-01-01', '2025-12-31')
  .select('NDVI')
  .mean();
var C_factor = ndvi.divide(ndvi.add(1)).multiply(-2).exp().rename('C_factor');

// Support Practice Factor (P) - simplified
var P_factor = ee.Image(1).where(slope.gt(5), 0.6)
  .where(slope.gt(10), 0.5)
  .where(slope.gt(20), 0.4)
  .rename('P_factor');

// Combine all factors
var E = R_factor.multiply(K_factor)
  .multiply(LS_factor)
  .multiply(C_factor)
  .multiply(P_factor)
  .rename('RUSLE')
  .clip(mozambique);

// CLDI components

// FVC: Fractional Vegetation Coverage from MODIS NDVI (2025)
var modisNdvi = ee.ImageCollection('MODIS/061/MOD13A1')
  .filterDate('2025-01-01', '2025-12-31')
  .select('NDVI')
  .mean();
var ndviStats = modisNdvi.reduceRegion({
  reducer: ee.Reducer.percentile([5, 95]),
  geometry: mozambique,
  scale: 500,
  bestEffort: true
});
var ndviMin = ee.Number(ndviStats.get('NDVI_p5'));
var ndviMax = ee.Number(ndviStats.get('NDVI_p95'));
var FVC = modisNdvi.subtract(ndviMin).divide(ndviMax.subtract(ndviMin)).rename('FVC');

// TVDI: Temperature Vegetation Dryness Index from MODIS LST and NDVI
var modisLst = ee.ImageCollection('MODIS/061/MOD11A2')
  .filterDate('2025-01-01', '2025-12-31')
  .select('LST_Day_1km')
  .mean()
  .multiply(0.02)  // convert to Kelvin (scale factor)
  .rename('LST');
var lstStats = modisLst.reduceRegion({
  reducer: ee.Reducer.minMax(),
  geometry: mozambique,
  scale: 1000,
  bestEffort: true
});
var lstMin = ee.Number(lstStats.get('LST_min'));
var lstMax = ee.Number(lstStats.get('LST_max'));
var TVDI = modisLst.subtract(lstMin).divide(lstMax.subtract(lstMin)).rename('TVDI');

// WCE: Wind Erosion Climate Erosivity (simplified from ERA5 wind speed)
var era5Wind = ee.ImageCollection('ECMWF/ERA5/MONTHLY')
  .filterDate('2025-01-01', '2025-12-31')
  .select('u10')
  .mean()
  .rename('WCE');
var WCE = era5Wind;

// La: Land Use Index from WorldCover (assigned weights)
var laWeights = ee.Image(0).clip(mozambique)
  .where(worldcover.select(10), 0.1)   // Tree cover
  .where(worldcover.select(20), 0.3)   // Shrubland
  .where(worldcover.select(30), 0.5)   // Grassland
  .where(worldcover.select(40), 0.6)   // Cropland
  .where(worldcover.select(50), 0.9)   // Built-up
  .where(worldcover.select(60), 0.8)   // Bare/sparse
  .where(worldcover.select(70), 0.9)   // Snow/ice
  .where(worldcover.select(80), 0.9)   // Water
  .where(worldcover.select(90), 0.7);  // Wetland
var La = laWeights.rename('La');

function normalize(image, name) {
  var stats = image.reduceRegion({
    reducer: ee.Reducer.minMax(),
    geometry: mozambique,
    scale: 1000,
    bestEffort: true
  });
  var min = ee.Number(stats.get(name + '_min'));
  var max = ee.Number(stats.get(name + '_max'));
  return image.subtract(min).divide(max.subtract(min)).rename(name + '_norm');
}

var S_norm = normalize(S, 'NDSI');
var E_norm = normalize(E, 'RUSLE');
var FVC_norm = normalize(FVC, 'FVC');
var TVDI_norm = normalize(TVDI, 'TVDI');
var WCE_norm = normalize(WCE, 'WCE');
var La_norm = normalize(La, 'La');


var CLDI = ee.Image(0)
  .add(FVC_norm.multiply(0.241))
  .add(TVDI_norm.multiply(0.518))
  .add(WCE_norm.multiply(0.086))
  .add(La_norm.multiply(0.154))
  .rename('CLDI');
var CLDI_norm = normalize(CLDI, 'CLDI');

var FDI = ee.Image(0)
  .add(S_norm.multiply(0.260))
  .add(E_norm.multiply(0.633))
  .add(CLDI_norm.multiply(0.106))
  .rename('FDI');


var FDI_cropland = FDI.updateMask(croplandMask);
var NPP_cropland = npp.updateMask(croplandMask);

var points = ee.FeatureCollection.randomPoints({
  region: mozambique,
  points: 1000,
  seed: 123,
  maxError: 1000
});

var sampled = FDI_cropland.addBands(NPP_cropland).sampleRegions({
  collection: points,
  scale: 500,
  geometries: true
});

Export.table.toDrive({
  collection: sampled,
  description: 'FDI_NPP_validation_Mozambique_2025',
  fileFormat: 'CSV',
  folder: 'GEE_exports'
});

print('Validation sample exported to Drive. Compute correlation, R², RMSE externally.');

var chart = ui.Chart.feature.byFeature(sampled, 'FDI', 'Npp')
  .setChartType('ScatterChart')
  .setOptions({
    title: 'FDI vs MODIS NPP on croplands (Mozambique 2025)',
    hAxis: {title: 'FDI'},
    vAxis: {title: 'NPP (kg C/m²/yr)'},
    pointSize: 3,
    trendlines: {0: {type: 'linear', showR2: true, visibleInLegend: true}}
  });
print(chart);

Export.image.toDrive({
  image: FDI_cropland,
  description: 'FDI_Mozambique_2025',
  folder: 'GEE_exports',
  region: mozambique.geometry().bounds(),
  scale: 500,
  maxPixels: 1e9,
  crs: 'EPSG:4326'
});

print('Export tasks started. Check the Tasks tab for progress.');