#!/usr/bin/env Rscript
# Modelo REGIONAL — EI por región sobre márgenes de BLOQUE (municipio)
# ===================================================================
# Calibra nslphom dentro de cada región (homogeneidad regional, no nacional) y guarda
# la matriz de transferencia de cada región. Esquiva el O(n²): cada región es chica.
#
# Uso: Rscript ei_regiones.R <r1blocs.csv> <r2blocs.csv> <region.csv> <out_prefix> <metodo>

suppressMessages(library(lphom))
a <- commandArgs(trailingOnly = TRUE)
m1 <- as.matrix(read.csv(a[1], check.names = FALSE))
m2 <- as.matrix(read.csv(a[2], check.names = FALSE))
reg <- read.csv(a[3], colClasses = "character")[[1]]
pref <- a[4]; metodo <- if (length(a) >= 5) a[5] else "nslphom"
fn <- switch(metodo, nslphom = nslphom, tslphom = tslphom, lphom = lphom)

for (rr in sort(unique(reg))) {
  if (rr == "OTRO") next
  idx <- which(reg == rr); if (length(idx) < 20) next
  x1 <- m1[idx, , drop = FALSE]; x2 <- m2[idx, , drop = FALSE]
  x1 <- x1[, colSums(x1) > 0, drop = FALSE]; x2 <- x2[, colSums(x2) > 0, drop = FALSE]
  out <- tryCatch(fn(x1, x2, new_and_exit_voters = "raw"), error = function(e) NULL)
  if (is.null(out)) { cat("region", rr, "FALLÓ\n"); next }
  R <- ncol(x1); C <- ncol(x2)
  vtm <- out$VTM[seq_len(R), seq_len(C), drop = FALSE]
  write.csv(round(as.data.frame(vtm), 5), paste0(pref, "_", rr, ".csv"), row.names = TRUE)
  cat(sprintf("region %-16s n=%d HETe=%.2f -> %s_%s.csv\n", rr, length(idx), out$HETe, basename(pref), rr))
}
