#!/usr/bin/env Rscript
# FASE 4 · Calibración EI con nslphom (familia LP, frontera del estado del arte)
# ==============================================================================
# Lee dos matrices municipio×opción (R1 y R2) en CSV y estima la matriz de
# transferencia de votos R1->R2 por inferencia ecológica (nslphom, paquete lphom).
#
# Uso:  Rscript ei_nslphom.R <r1.csv> <r2.csv> <out_prefix>
# Salidas:
#   <out_prefix>_vtm.csv         matriz de transferencia (proporciones fila, R×C)
#   <out_prefix>_vtm_votos.csv   transferencias en votos
#   <out_prefix>_diag.csv        diagnósticos: HETe, n_unidades, R, C, error de ajuste
#   <out_prefix>_r2_recuperado.csv  márgenes R2 reconstruidos vs observados (bondad de ajuste)

suppressMessages(library(lphom))
args <- commandArgs(trailingOnly = TRUE)
r1_csv <- args[1]; r2_csv <- args[2]; pref <- args[3]
metodo <- if (length(args) >= 4) args[4] else "nslphom"   # nslphom | tslphom | lphom

m1 <- as.matrix(read.csv(r1_csv, check.names = FALSE))
m2 <- as.matrix(read.csv(r2_csv, check.names = FALSE))

# nslphom (refinamiento por unidad) no escala en RAM a ~10k+ unidades; tslphom/lphom sí.
fn <- switch(metodo, nslphom = nslphom, tslphom = tslphom, lphom = lphom)
out <- fn(m1, m2, new_and_exit_voters = "raw")

# --- matriz de transferencia (proporciones) ---
vtm <- as.data.frame(round(out$VTM, 6))
write.csv(vtm, paste0(pref, "_vtm.csv"), row.names = TRUE)

# --- transferencias en votos (si existe) ---
if (!is.null(out$VTM.votes)) {
  write.csv(as.data.frame(round(out$VTM.votes, 2)),
            paste0(pref, "_vtm_votos.csv"), row.names = TRUE)
}

# --- bondad de ajuste interna: márgenes R2 reconstruidos vs observados ---
# colSums de las transferencias en votos = R2 predicho por columna; comparar con observado.
obs_r2 <- colSums(m2)
if (!is.null(out$VTM.votes)) {
  # VTM.votes: filas = opciones R1 (+ entradas), col = opciones R2 (+ salidas)
  vv <- out$VTM.votes
  cols_r2 <- intersect(colnames(vv), names(obs_r2))
  pred_r2 <- colSums(vv[, cols_r2, drop = FALSE])
  cmp <- data.frame(opcion = cols_r2, observado = obs_r2[cols_r2],
                    predicho = round(pred_r2[cols_r2], 1))
  cmp$dif <- cmp$predicho - cmp$observado
  cmp$dif_rel_pct <- round(100 * cmp$dif / cmp$observado, 3)
  write.csv(cmp, paste0(pref, "_r2_recuperado.csv"), row.names = FALSE)
  err <- max(abs(cmp$dif_rel_pct))
} else {
  err <- NA
}

# --- diagnósticos ---
diag <- data.frame(
  n_unidades = nrow(m1), R = ncol(m1), C = ncol(m2),
  HETe = round(out$HETe, 4),
  error_ajuste_max_pct = round(err, 4)
)
write.csv(diag, paste0(pref, "_diag.csv"), row.names = FALSE)
cat("nslphom OK | HETe =", round(out$HETe, 4),
    "| error ajuste máx (%) =", round(err, 4), "\n")
