# ============================================================
# REVISED DRY vs WET SEM
# Mozambique Farmland Degradation Study
#
# What this script does
#  1. Fits M1 (mediation only, your original) and M2 (adds direct
#     climate -> FDI paths) for each season
#  2. Uses MLR (robust SE) for fit/tests and bootstrap for CIs of
#     direct, indirect and total effects
#  3. Compares M1 vs M2 (is NDVI full or partial mediator?)
#  4. Checks spatial autocorrelation (Moran's I) of residuals
#  5. Exports one combined effects table
#  6. Draws a fixed publication figure (dry | wet) with direct paths
# ============================================================

# install.packages(c("readxl","dplyr","lavaan","spdep","ggplot2","gridExtra"))
library(readxl)
library(dplyr)
library(lavaan)
library(spdep)
library(ggplot2)
library(gridExtra)

set.seed(123)

# ------------------------------------------------------------
# 1. READ + PREPARE DATA (same file paths as before)
# ------------------------------------------------------------
base <- "D:/PHD CHINA/Research/GWR SEM GWTR FDI Moz analysis/SEM R studio/Data/"

prep <- function(path, ndvi, rain, rx5) {
  d <- read_excel(path)
  d %>%
    transmute(
      Latitude, Longitude,
      FDI_z  = as.numeric(scale(FDI)),
      NDVI_z = as.numeric(scale(.data[[ndvi]])),
      Rain_z = as.numeric(scale(.data[[rain]])),
      Rx5_z  = as.numeric(scale(.data[[rx5]]))
    )
}

dry <- prep(paste0(base, "SEM data dry 2001-2025.xlsx"),
            "Dry_NDVI_Anom", "Dry_Rain_Anom", "Dry_Rx5day")
wet <- prep(paste0(base, "SEM data wet 2001-2025.xlsx"),
            "Wet_NDVI_Anom", "Wet_Rain_Anom", "Wet_Rx5day")

# ------------------------------------------------------------
# 2. MODELS
# ------------------------------------------------------------
# M1: mediation only (original model, df = 2)
m1 <- '
  NDVI_z ~ a1*Rain_z + a2*Rx5_z
  FDI_z  ~ b*NDVI_z
  Rain_z ~~ Rx5_z
  ind_rain := a1*b
  ind_rx5  := a2*b
'

# M2: adds direct climate -> FDI paths (saturated, df = 0)
m2 <- '
  NDVI_z ~ a1*Rain_z + a2*Rx5_z
  FDI_z  ~ b*NDVI_z + c1*Rain_z + c2*Rx5_z
  Rain_z ~~ Rx5_z

  ind_rain := a1*b
  ind_rx5  := a2*b
  tot_rain := c1 + a1*b
  tot_rx5  := c2 + a2*b
'

# ------------------------------------------------------------
# 3. FIT MODELS
#    MLR = robust (Huber-White) SEs and scaled test statistics,
#    protects against non-normality (NDVI is skewed).
#    Bootstrap CIs are fitted with ML (MLR cannot be combined
#    with bootstrap in lavaan).
# ------------------------------------------------------------
fit_season <- function(dat, n_boot = 2000) {
  list(
    m1_mlr  = sem(m1, data = dat, estimator = "MLR"),
    m2_mlr  = sem(m2, data = dat, estimator = "MLR"),
    m2_boot = sem(m2, data = dat, estimator = "ML",
                  se = "bootstrap", bootstrap = n_boot,
                  parallel = "snow",
                  ncpus = max(1, parallel::detectCores() - 1))
  )
}

cat("Fitting dry season (bootstrap may take a few minutes)...\n")
dry_fits <- fit_season(dry)
cat("Fitting wet season...\n")
wet_fits <- fit_season(wet)

# ------------------------------------------------------------
# 4. FIT + MODEL COMPARISON
# ------------------------------------------------------------
fit_tab <- function(f, season) {
  fm <- fitMeasures(f$m1_mlr,
        c("chisq.scaled", "df", "pvalue.scaled", "cfi.robust",
          "tli.robust", "rmsea.robust", "srmr", "aic", "bic"))
  data.frame(Season = season, Model = "M1 mediation only",
             t(round(fm, 3)), row.names = NULL)
}
fit_all <- rbind(fit_tab(dry_fits, "Dry"), fit_tab(wet_fits, "Wet"))
print(fit_all)
write.csv(fit_all, "SEM_M1_Fit_Robust.csv", row.names = FALSE)

cat("\nDRY: M1 vs M2 (do direct paths improve the model?)\n")
print(lavTestLRT(dry_fits$m1_mlr, dry_fits$m2_mlr))
cat("\nWET: M1 vs M2\n")
print(lavTestLRT(wet_fits$m1_mlr, wet_fits$m2_mlr))
# M2 is saturated (df = 0), so its fit indices are not informative;
# judge it by the direct-path estimates and the M1-vs-M2 test.

# ------------------------------------------------------------
# 5. COMBINED EFFECTS TABLE (bootstrap percentile 95% CIs)
#    Variables are z-scored, so unstandardized = standardized.
# ------------------------------------------------------------
effects_tab <- function(fit, season) {
  pe <- parameterEstimates(fit, boot.ci.type = "perc", level = 0.95)
  pe <- pe %>%
    filter(label %in% c("a1", "a2", "b", "c1", "c2",
                        "ind_rain", "ind_rx5", "tot_rain", "tot_rx5")) %>%
    mutate(
      Effect = recode(label,
        a1 = "Rainfall anomaly -> NDVI",
        a2 = "Rx5day -> NDVI",
        b  = "NDVI -> FDI",
        c1 = "Rainfall anomaly -> FDI (direct)",
        c2 = "Rx5day -> FDI (direct)",
        ind_rain = "Rainfall anomaly -> NDVI -> FDI (indirect)",
        ind_rx5  = "Rx5day -> NDVI -> FDI (indirect)",
        tot_rain = "Rainfall anomaly -> FDI (total)",
        tot_rx5  = "Rx5day -> FDI (total)"),
      Season = season
    ) %>%
    select(Season, Effect, Estimate = est, SE = se,
           CI_low = ci.lower, CI_high = ci.upper, p = pvalue)
  pe
}

effects <- rbind(effects_tab(dry_fits$m2_boot, "Dry"),
                 effects_tab(wet_fits$m2_boot, "Wet"))
effects[, c("Estimate", "SE", "CI_low", "CI_high")] <-
  round(effects[, c("Estimate", "SE", "CI_low", "CI_high")], 3)
effects$p <- signif(effects$p, 3)
effects$Sig_by_CI <- ifelse(effects$CI_low * effects$CI_high > 0, "yes", "no")

print(effects)
write.csv(effects, "SEM_M2_Effects_Table.csv", row.names = FALSE)

# R-squared
cat("\nR-squared (M2)\n")
cat("Dry:\n"); print(round(inspect(dry_fits$m2_mlr, "r2"), 3))
cat("Wet:\n"); print(round(inspect(wet_fits$m2_mlr, "r2"), 3))

# ------------------------------------------------------------
# 6. SPATIAL AUTOCORRELATION OF RESIDUALS (Moran's I)
#    If significant, SEs/p-values are too optimistic.
# ------------------------------------------------------------
moran_check <- function(dat, season, k = 8) {
  xy <- cbind(dat$Longitude, dat$Latitude)
  lw <- nb2listw(knn2nb(knearneigh(xy, k = k, longlat = TRUE)),
                 style = "W")
  r_ndvi <- residuals(lm(NDVI_z ~ Rain_z + Rx5_z, data = dat))
  r_fdi  <- residuals(lm(FDI_z ~ NDVI_z + Rain_z + Rx5_z, data = dat))
  mi <- function(r, nm) {
    t <- moran.test(r, lw)
    data.frame(Season = season, Residuals = nm,
               Morans_I = round(unname(t$estimate["Moran I statistic"]), 3),
               p = signif(t$p.value, 3))
  }
  rbind(mi(r_ndvi, "NDVI equation"), mi(r_fdi, "FDI equation"))
}

moran_all <- rbind(moran_check(dry, "Dry"), moran_check(wet, "Wet"))
print(moran_all)
write.csv(moran_all, "SEM_Morans_I_Residuals.csv", row.names = FALSE)
# If Moran's I is high: report it as a limitation, and/or refit on a
# spatially thinned subsample (e.g. keep every 3rd-5th grid cell) to
# check that the main paths survive.

# ------------------------------------------------------------
# 7. PUBLICATION FIGURE (fixed: trailing comma removed,
#    values pulled automatically from the fitted models)
# ------------------------------------------------------------
stars <- function(p) ifelse(p < 0.001, "***",
                     ifelse(p < 0.01, "**",
                     ifelse(p < 0.05, "*", "ns")))

get_vals <- function(fit_mlr) {
  s <- standardizedSolution(fit_mlr)
  g <- function(lhs, op, rhs) s[s$lhs == lhs & s$op == op & s$rhs == rhs, ]
  r2 <- inspect(fit_mlr, "r2")
  list(
    rain_ndvi = g("NDVI_z", "~", "Rain_z"),
    rx5_ndvi  = g("NDVI_z", "~", "Rx5_z"),
    ndvi_fdi  = g("FDI_z",  "~", "NDVI_z"),
    rain_fdi  = g("FDI_z",  "~", "Rain_z"),
    rx5_fdi   = g("FDI_z",  "~", "Rx5_z"),
    rain_rx5  = g("Rain_z", "~~", "Rx5_z"),
    ndvi_r2 = r2["NDVI_z"], fdi_r2 = r2["FDI_z"]
  )
}

lab <- function(row, greek = "\u03B2") {
  sprintf("%s = %.2f%s", greek, row$est.std, stars(row$pvalue))
}

make_sem_plot <- function(v, season, panel, font = "serif") {

  nodes <- data.frame(
    x = c(-2.4, 2.4, 0, 0),
    y = c(1.5, 1.5, 0, -1.8),
    label = c(
      "Rainfall\nanomaly",
      "Rx5day",
      sprintf("NDVI anomaly\nR\u00B2 = %.3f", v$ndvi_r2),
      sprintf("Farmland Degradation\nIndex (FDI)\nR\u00B2 = %.3f", v$fdi_r2)
    ),                                   # <- no trailing comma here
    type = c("Climate", "Climate", "Mediator", "Outcome")
  )

  path_labels <- data.frame(
    x = c(-1.35, 1.35, 0.35, -1.75, 1.75),
    y = c(0.95, 0.95, -0.95, -0.55, -0.55),
    label = c(lab(v$rain_ndvi), lab(v$rx5_ndvi), lab(v$ndvi_fdi),
              lab(v$rain_fdi),  lab(v$rx5_fdi))
  )

  arr <- arrow(length = unit(0.20, "cm"), type = "closed")

  ggplot() +
    # climate covariance
    annotate("curve", x = -2.05, y = 1.80, xend = 2.05, yend = 1.80,
             curvature = -0.20, linewidth = 0.8,
             arrow = arrow(length = unit(0.18, "cm"), type = "closed",
                           ends = "both")) +
    # main (mediated) paths
    annotate("segment", x = -2.25, y = 1.25, xend = -0.25, yend = 0.25,
             linewidth = 0.9, arrow = arr) +
    annotate("segment", x = 2.25, y = 1.25, xend = 0.25, yend = 0.25,
             linewidth = 0.9, arrow = arr) +
    annotate("segment", x = 0, y = -0.35, xend = 0, yend = -1.35,
             linewidth = 0.9, arrow = arr) +
    # direct climate -> FDI paths (dashed)
    annotate("segment", x = -2.4, y = 1.15, xend = -0.75, yend = -1.55,
             linewidth = 0.7, linetype = "dashed", arrow = arr) +
    annotate("segment", x = 2.4, y = 1.15, xend = 0.75, yend = -1.55,
             linewidth = 0.7, linetype = "dashed", arrow = arr) +
    # nodes
    geom_label(data = nodes, aes(x, y, label = label, fill = type),
               family = font, fontface = "bold", size = 4.0,
               lineheight = 0.95, label.padding = unit(0.35, "lines"),
               label.r = unit(0.05, "lines"), linewidth = 0.6) +
    # coefficient labels
    geom_label(data = path_labels, aes(x, y, label = label),
               family = font, fontface = "bold", size = 3.6,
               fill = "white", linewidth = 0) +
    annotate("label", x = 0, y = 2.08,
             label = sprintf("r = %.2f%s", v$rain_rx5$est.std,
                             stars(v$rain_rx5$pvalue)),
             family = font, fontface = "bold", size = 3.6,
             fill = "white", linewidth = 0) +
    annotate("text", x = 0, y = 2.65, family = font, fontface = "bold",
             size = 5.5, label = paste0("(", panel, ") ", season)) +
    annotate("text", x = 0, y = -2.65, family = font, size = 3.4,
             label = "Solid = mediated path; dashed = direct path.  *** p < 0.001, ** p < 0.01, * p < 0.05, ns = not significant") +
    scale_fill_manual(values = c(Climate = "#5B9BD5",
                                 Mediator = "#70AD47",
                                 Outcome = "#ED7D31")) +
    coord_cartesian(xlim = c(-3.3, 3.3), ylim = c(-2.9, 2.9), clip = "off") +
    theme_void() +
    theme(legend.position = "none",
          plot.margin = margin(20, 20, 20, 20))
}

dry_plot <- make_sem_plot(get_vals(dry_fits$m2_mlr), "Dry season", "a")
wet_plot <- make_sem_plot(get_vals(wet_fits$m2_mlr), "Wet season", "b")

combined_plot <- arrangeGrob(dry_plot, wet_plot, ncol = 2)

grid::grid.newpage()
grid::grid.draw(combined_plot)

ggsave("SEM_Dry_Wet_Publication.pdf", combined_plot,
       width = 13, height = 6.5, units = "in", device = cairo_pdf)
ggsave("SEM_Dry_Wet_Publication.png", combined_plot,
       width = 13, height = 6.5, units = "in", dpi = 600)

cat("\nDone. Files written to:", getwd(), "\n")
