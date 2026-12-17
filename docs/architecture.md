# Execution and storage

1. Generate events in memory and validate domain, time and primary key assumptions.
2. Rebuild SQLite dimensions and facts locally. Check foreign keys and database integrity.
3. Compute chronological features in pandas. SQL independently computes prior-day counts for parity tests.
4. Fit models and persist holdout scores in SQLite. A compressed joblib bundle stores the winner, diagnostics, validation and test reports and local sensitivities.
5. Streamlit caches that bundle per process. Policy changes operate on copies. SQL reads approved queries with a bound row limit.

Run training offline with the app stopped. The database rebuild replaces generated tables. Keep both artifacts together and restart after changes. Only load locally generated trusted joblib files. A cloud cold start builds missing artifacts on ephemeral storage. Concurrent multi-process builds and persistent case tracking are outside scope.
