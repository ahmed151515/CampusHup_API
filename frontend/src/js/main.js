window.db = null;
const request = indexedDB.open("CampusHubDB", 2);

request.onupgradeneeded = (e) => {
    const db = e.target.result;
    if (!db.objectStoreNames.contains("files")) db.createObjectStore("files", { keyPath: "id" });
    if (!db.objectStoreNames.contains("books")) db.createObjectStore("books", { keyPath: "id" });
};

request.onsuccess = (e) => {
    window.db = e.target.result;
    window.dispatchEvent(new Event('db-ready'));
};
