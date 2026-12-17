CREATE TABLE customers(customer INTEGER PRIMARY KEY);
CREATE TABLE merchants(merchant INTEGER PRIMARY KEY, segment TEXT NOT NULL);
CREATE TABLE events(id INTEGER PRIMARY KEY,ts TEXT UNIQUE NOT NULL,customer INTEGER REFERENCES customers,merchant INTEGER REFERENCES merchants,device INTEGER, region INTEGER, channel TEXT, method TEXT, amount REAL CHECK(amount>0),fraud INTEGER CHECK(fraud IN(0,1)));
CREATE INDEX customer_time ON events(customer,ts);
CREATE INDEX merchant_time ON events(merchant,ts);
CREATE TABLE scores(id INTEGER PRIMARY KEY REFERENCES events,risk REAL, anomaly REAL);
