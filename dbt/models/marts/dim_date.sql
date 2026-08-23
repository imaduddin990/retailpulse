select d::date date_day, extract(isodow from d)::int day_of_week, extract(month from d)::int month_number, extract(year from d)::int year_number
from generate_series('2026-01-01'::date, '2027-12-31'::date, interval '1 day') d
