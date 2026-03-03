CREATE TABLE IF NOT EXISTS bronze_tmdb_movies (
  movie_id          INT PRIMARY KEY,
  title             TEXT,
  release_year      INT,
  original_language TEXT,
  status            TEXT,
  budget            BIGINT,
  revenue           BIGINT,
  runtime           INT,
  popularity        DOUBLE PRECISION,
  vote_average      DOUBLE PRECISION,
  vote_count        INT,
  genre_count       INT,
  genres            TEXT,
  cast_size         INT,
  crew_size         INT,
  has_director      INT
);  