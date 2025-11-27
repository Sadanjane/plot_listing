CREATE TABLE IF NOT EXISTS listings (
  id SERIAL PRIMARY KEY,
  plot_id TEXT UNIQUE NOT NULL,
  title TEXT,
  location TEXT,
  category TEXT,
  price NUMERIC,
  availability BOOLEAN DEFAULT TRUE,
  details JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE IF NOT EXISTS inquiries (
  id SERIAL PRIMARY KEY,
  listing_id INTEGER REFERENCES listings(id),
  name TEXT,
  email TEXT,
  phone TEXT,
  message TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);
