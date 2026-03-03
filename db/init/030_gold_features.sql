CREATE OR REPLACE VIEW gold_ml_features AS
SELECT
  movie_id,
  title,
  release_year,
  original_language,
  status,
  budget,
  revenue,
  runtime,
  popularity,
  vote_average,
  vote_count,
  genre_count,
  genres,
  cast_size,
  crew_size,
  has_director,

  LN(budget::numeric + 1)  AS log_budget,
  LN(revenue::numeric + 1) AS log_revenue,
  (revenue::numeric / NULLIF(budget::numeric, 0)) AS roi,

  CASE
    WHEN revenue::numeric >= 2 * budget::numeric THEN 1 ELSE 0
  END AS is_hit,

  CASE
    WHEN runtime < 80 THEN 'short'
    WHEN runtime < 120 THEN 'standard'
    ELSE 'long'
  END AS runtime_bucket,

  CASE
    WHEN vote_count < 500 THEN 'low'
    WHEN vote_count < 5000 THEN 'mid'
    ELSE 'high'
  END AS votes_bucket

FROM bronze_tmdb_movies;