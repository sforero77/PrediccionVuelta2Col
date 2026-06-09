#!/usr/bin/env Rscript
# FASE 4 · CERTIFICACIÓN (Compuerta 4) — nslphom sobre ei.Datasets (verdad conocida)
# =================================================================================
# Corre nuestra implementación (nslphom) sobre datasets con la matriz de transferencia
# REAL conocida (NZ/Escocia, voto dividido) y mide el error vs la verdad de terreno.
# Si el error está en el rango publicado de nslphom (~pocos %), la implementación queda
# certificada (SC-3). Si no, la calibración no es confiable -> no se transporta nada.
#
# Uso: Rscript certificar_eidatasets.R <dataset> <max_distritos> <out.csv>
#   p.ej. Rscript ... ei_NZ_2002 20 data/interim/calib/cert_NZ2002.csv

suppressMessages({library(lphom); library(ei.Datasets)})
args <- commandArgs(trailingOnly = TRUE)
dsname <- args[1]; maxd <- as.integer(args[2]); outcsv <- args[3]

e <- new.env(); data(list = dsname, package = "ei.Datasets", envir = e)
d <- e[[dsname]]
nd <- min(nrow(d), maxd)

num_only <- function(df) {
  df <- as.data.frame(df)
  keep <- sapply(df, is.numeric)
  as.matrix(df[, keep, drop = FALSE])
}

# Cada distrito es un problema EI independiente con su propia R×C -> error POR DISTRITO
# (métrica estándar; no se agregan distritos de distinta dimensión).
errs <- c(); errs_w <- c(); pesos <- c()
for (i in seq_len(nd)) {
  m1 <- num_only(d$Votes_to_parties[[i]])        # mesas × partidos (R1)
  m2 <- num_only(d$Votes_to_candidates[[i]])     # mesas × candidatos (R2)
  truth <- as.matrix(as.data.frame(d$District_cross_votes[[i]])[, -1, drop = FALSE])  # partidos × candidatos
  if (nrow(truth) != ncol(m1) || ncol(truth) != ncol(m2)) next   # dims deben casar
  out <- tryCatch(nslphom(m1, m2, new_and_exit_voters = "raw"), error = function(e) NULL)
  if (is.null(out)) next
  est <- out$VTM.votes[seq_len(ncol(m1)), seq_len(ncol(m2)), drop = FALSE]  # votos partido→candidato

  # MAE en proporciones-fila |estimado - real| promedio por celda
  pt <- prop.table(truth, 1); pe <- prop.table(est, 1)
  pt[is.na(pt)] <- 0; pe[is.na(pe)] <- 0
  e <- mean(abs(pt - pe))
  errs <- c(errs, e); errs_w <- c(errs_w, e * sum(truth)); pesos <- c(pesos, sum(truth))
}

res <- data.frame(dataset = dsname, distritos = length(errs),
                  mae_distrital_medio = round(mean(errs), 4),
                  mae_distrital_mediana = round(median(errs), 4),
                  mae_ponderado_votos = round(sum(errs_w) / sum(pesos), 4))
write.csv(res, outcsv, row.names = FALSE)
cat(sprintf("%s | distritos=%d | MAE medio=%.4f | mediana=%.4f | ponderado=%.4f\n",
            dsname, length(errs), mean(errs), median(errs), sum(errs_w)/sum(pesos)))
