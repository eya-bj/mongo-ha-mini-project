// Initialises replica set rs0. Safe to run several times (does nothing if already initialised).
// Run by the "mongo-init" service; connected to mongo1.

const config = {
  _id: "rs0",
  members: [
    { _id: 0, host: "mongo1:27017" },
    { _id: 1, host: "mongo2:27017" },
    { _id: 2, host: "mongo3:27017" },
  ],
};

let initialised = false;
try {
  rs.status();
  initialised = true;
} catch (e) {
  // NotYetInitialized: expected on first start
}

if (initialised) {
  print("Replica set rs0 is already initialised, nothing to do.");
} else {
  print("Initialising replica set rs0...");
  printjson(rs.initiate(config));
}

// Wait until this node has been elected primary (max 60 s).
for (let i = 0; i < 60; i++) {
  if (db.hello().isWritablePrimary) {
    print("Primary elected: " + db.hello().me);
    break;
  }
  sleep(1000);
}

rs.status().members.forEach((m) => print(m.name + " -> " + m.stateStr));
