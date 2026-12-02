
var moz = ee.FeatureCollection("projects/ee-noveraazka0/assets/study_area");

var year = 2025;

Map.centerObject(moz, 6);

// Wet season (Nov–Mar)
var wetStart = ee.Date.fromYMD(year, 11, 1);
var wetEnd   = ee.Date.fromYMD(year + 1, 3, 31);

// Dry season (Apr–Oct)
var dryStart = ee.Date.fromYMD(year, 4, 1);
var dryEnd   = ee.Date.fromYMD(year, 10, 31);

var mozMask = ee.Image.constant(1).clip(moz).mask();
var worldcover = ee.ImageCollection("ESA/WorldCover/v200").first();
var cropMaskMoz = worldcover.eq(40).updateMask(mozMask);
var FDI = ee.Image("projects/ee-noveraazka0/assets/FDI_2025")
  .rename('FDI')
  .toFloat();

var chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY");

var modisLST = ee.ImageCollection("MODIS/061/MOD11A2");

var modisNDVI = ee.ImageCollection("MODIS/061/MOD13Q1");

function ndviAnomaly(start, end) {

  var current = modisNDVI
    .filterDate(start, end)
    .map(function(img){
      return img.select('NDVI').multiply(0.0001);
    })
    .mean();

  var baseline = modisNDVI
    .filterDate('2001-01-01','2025-12-31')
    .map(function(img){
      return img.select('NDVI').multiply(0.0001);
    })
    .mean();

  return current.subtract(baseline)
    .rename('NDVI_Anom');
}

function rainAnomaly(start, end) {

  var current = chirps
    .filterDate(start, end)
    .sum();

  var baseline = chirps
    .filterDate('2001-01-01','2025-12-31')
    .sum()
    .divide(25);

 return current.subtract(baseline)
  .rename('Rain_Anom')
  .toFloat();
}

function rx5day(start, end) {

  var daily = chirps.filterDate(start, end)
    .select('precipitation');

  var list = daily.toList(daily.size());

  var rx5 = ee.ImageCollection(
    ee.List.sequence(0, list.size().subtract(5)).map(function(i){

      i = ee.Number(i);

      return ee.ImageCollection(list.slice(i, i.add(5))).sum();

    })
  ).max();

 return rx5.rename('Rx5day').toFloat();
}


function heatwave(start, end) {

  var lst = modisLST
    .filterDate(start, end)
    .select('LST_Day_1km')
    .map(function(img){
      return img.multiply(0.02).subtract(273.15);
    });

  var threshold = lst.reduce(ee.Reducer.percentile([95]));

  return lst.map(function(img){
  return img.gt(threshold);
}).sum().rename('HeatwaveDays').toFloat();
}


var wetRain = rainAnomaly(wetStart, wetEnd);
var wetRx5  = rx5day(wetStart, wetEnd);
var wetHeat = heatwave(wetStart, wetEnd);
var wetNDVI = ndviAnomaly(wetStart, wetEnd);

var dryRain = rainAnomaly(dryStart, dryEnd);
var dryRx5  = rx5day(dryStart, dryEnd);
var dryHeat = heatwave(dryStart, dryEnd);
var dryNDVI = ndviAnomaly(dryStart, dryEnd);

var wetRain = rainAnomaly(wetStart, wetEnd)
  .rename('Wet_Rain_Anom');

var wetRx5 = rx5day(wetStart, wetEnd)
  .rename('Wet_Rx5day');

var wetHeat = heatwave(wetStart, wetEnd)
  .rename('Wet_Heatwave');

var wetNDVI = ndviAnomaly(wetStart, wetEnd)
  .rename('Wet_NDVI_Anom');

var dryRain = rainAnomaly(dryStart, dryEnd)
  .rename('Dry_Rain_Anom');

var dryRx5 = rx5day(dryStart, dryEnd)
  .rename('Dry_Rx5day');

var dryHeat = heatwave(dryStart, dryEnd)
  .rename('Dry_Heatwave');

var dryNDVI = ndviAnomaly(dryStart, dryEnd)
  .rename('Dry_NDVI_Anom');

var finalStack = ee.Image.cat([
  wetRain,
  wetRx5,
  wetHeat,
  wetNDVI,

  dryRain,
  dryRx5,
  dryHeat,
  dryNDVI,

  FDI
]).toFloat()

.updateMask(mozMask)
.updateMask(cropMaskMoz)
.clip(moz);


var samples = finalStack.sample({
  region: moz.geometry(),
  scale: 1000,
  geometries: true,
  tileScale: 4
});

// Add coordinates
var samples2 = samples.map(function(f){
  var c = f.geometry().coordinates();
  return f.set({
    Longitude: c.get(0),
    Latitude: c.get(1)
  });
});

var display = samples2.randomColumn('r')
  .filter(ee.Filter.lt('r', 0.01));

Map.addLayer(display, {color:'red'}, 'Sample Points');


Export.table.toDrive({
  collection: samples2,
  description: 'Moz_2025_Seasonal_Extreme_GWR_CSV',
  folder: 'GEE_Mozambique',
  fileFormat: 'CSV'
});

/
Export.image.toDrive({
  image: finalStack,
  description: 'Moz_2025_Seasonal_Extreme_GWR_TIF',
  folder: 'GEE_Mozambique',
  region: moz.geometry(),
  scale: 1000,
  maxPixels: 1e13
});

print('Bands:', finalStack.bandNames());
print('Sample size:', samples2.size());