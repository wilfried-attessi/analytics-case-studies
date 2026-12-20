# NYC Airbnb · Price and room-type summaries

Which boroughs have a higher median asking price, and how many listings actually have a price?

In our five-person sprint I implemented the overall and borough pricing summaries and the room-type distribution. The team removed **336 identical duplicates from 42,336 listings**. Pricing statistics used **41,990 valid prices** while room-type counts used the full **42,000 unique listings**. I also ran the integrated test suite.

## Run a small example

This independent Python example uses invented listings to demonstrate the counting rules. The team repository and original listings remain private.

```sh
python listings.py
python -m unittest -v
```

For your own CSV, run `python listings.py path/to/listings.csv`. Supply `id`, `neighbourhood_group`, `room_type` and `price`. The script accepts positive amounts with optional dollar signs and thousands separators. It rejects conflicting records for a listing ID, counts missing boroughs separately and shows valid prices alongside each median.

**Interpretation.** These are advertised nightly prices. A higher asking price does not establish occupancy or realized revenue. A high mean relative to the median is a reason to examine the upper end of the distribution.
