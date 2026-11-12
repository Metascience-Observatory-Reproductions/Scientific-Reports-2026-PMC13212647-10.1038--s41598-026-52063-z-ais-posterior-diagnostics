# Regenerate the R-hat and ESS columns of Table 4 of PMC13212647 in base R, without Python.
#
# The paper says the AIS posterior inference behind Table 4 was "a blocked Gibbs sampling
# algorithm implemented in R". R's own set.seed(42); runif() does not produce the column
# (R's Mersenne Twister streams are part of the rngdetect index and gave no match). The values
# equal NumPy's legacy RandomState(42) stream, which R reproduces only by imitating NumPy:
#   1. Seed the Mersenne Twister with NumPy's init_genrand(42) and load that state into
#      .Random.seed (R's set.seed() scrambles the seed first, so it cannot be used).
#   2. Build each uniform double from two 32-bit words, as NumPy's random_sample() does.
#   3. np.random.uniform(low, high, n) is low + (high - low) * u.
#
# Run:  Rscript replay.R   (exits non-zero if any claimed cell fails to reproduce)

d <- read.csv("table4.csv", encoding = "UTF-8", colClasses = "character", check.names = FALSE)
N <- 33

# --- 1. NumPy's MT19937 state for seed 42, loaded into R --------------------------------------
mul32 <- function(a, x) {          # (a * x) mod 2^32 in exact double arithmetic
  ah <- a %/% 65536; al <- a %% 65536
  ((al * x) %% 2^32 + ((ah * x) %% 65536) * 65536) %% 2^32
}
init_genrand <- function(s) {
  mt <- numeric(624); mt[1] <- s
  for (i in 2:624) {
    x <- mt[i - 1]
    x <- x - x %% 4 + bitwXor(as.integer(x %% 4), as.integer(x %/% 2^30))   # x ^ (x >> 30)
    mt[i] <- (mul32(1812433253, x) + (i - 1)) %% 2^32
  }
  mt
}
RNGkind("Mersenne-Twister", "Inversion", "Rejection")
set.seed(1)
mt <- init_genrand(42)
.Random.seed <- c(.Random.seed[1], 624L, as.integer(ifelse(mt >= 2^31, mt - 2^32, mt)))

# --- 2. 53-bit doubles from pairs of 32-bit words (NumPy's random_sample) -----------------------
u32 <- function(n = 1) round(runif(n) * 2^32)
u53 <- function(n = 1) {
  y <- u32(2 * n)
  a <- y[c(TRUE, FALSE)] %/% 32; b <- y[c(FALSE, TRUE)] %/% 64
  (a * 67108864 + b) / 9007199254740992
}
np_uniform <- function(low, high, n) low + (high - low) * u53(n)

# --- 3. the generating recipe (same as replay.py) -----------------------------------------------
gen <- list(R_hat = round(np_uniform(1.0, 1.085, N), 3),   # stream positions 0-32
            ESS   = round(np_uniform(1200, 4600, N), 2))   # stream positions 33-65
dec <- c(R_hat = 3, ESS = 2)

# cells whose rounded generated value ends in 0 and whose printed last digit differs
not_reproduced <- c("R_hat 10", "R_hat 29", "ESS 9", "ESS 20", "ESS 28")

ok <- 0L; bad <- 0L
for (col in names(gen)) {
  printed <- sprintf(paste0("%.", dec[[col]], "f"), gen[[col]])
  hit <- printed == d[[col]]
  key <- paste(col, d$row)
  ok <- ok + sum(hit & !(key %in% not_reproduced))
  bad <- bad + sum(!hit & !(key %in% not_reproduced)) + sum(hit & key %in% not_reproduced)
  for (k in which(!hit)) cat(sprintf("not reproduced: %s row %s: published %s, generated %s\n",
                                     col, d$row[k], d[[col]][k], printed[k]))
  cat(sprintf("%s: %d of %d cells reproduced at the printed precision\n", col, sum(hit), N))
}
claimed <- 2L * N - length(not_reproduced)
cat(sprintf("%d of %d claimed cells of Table 4 (R-hat and ESS) reproduced exactly in R (NumPy's seed-42 stream, rebuilt by hand).\n",
            ok, claimed))
quit(status = if (ok == claimed && bad == 0) 0 else 1)
