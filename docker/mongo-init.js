// Initial setup for MongoDB collections & indexes
db = db.getSiblingDB('snh48_osint');

db.createCollection('chat_logs');
db.chat_logs.createIndex({ roomId: 1, timestamp: -1 });
db.chat_logs.createIndex({ senderId: 1 });

db.createCollection('footprints');
db.footprints.createIndex({ memberId: 1, visitedRoomId: 1, timestamp: -1 });

db.createCollection('ccv_metrics');
db.ccv_metrics.createIndex({ liveId: 1, timestamp: 1 });

print("MongoDB collections and indexes initialized successfully.");

