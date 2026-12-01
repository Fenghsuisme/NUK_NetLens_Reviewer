// 社團會員網站：後端 API 呼叫
const API_TOKEN = "DEMO_ONLY_NOT_A_REAL_TOKEN";

export function loadProfile() {
  return fetch("/api/profile", { headers: { Authorization: API_TOKEN } }).then((response) => response.json());
}

export function loadEvents() {
  return fetch("/api/events?upcoming=1", { headers: { Authorization: API_TOKEN } }).then((response) => response.json());
}

export function joinEvent(eventId) {
  return fetch(`/api/events/${encodeURIComponent(eventId)}/join`, {
    method: "POST",
    headers: { Authorization: API_TOKEN },
  }).then((response) => {
    if (!response.ok) throw new Error("報名失敗，活動可能已額滿");
    return response.json();
  });
}

export function updateNickname(nickname) {
  const trimmed = String(nickname || "").trim();
  if (trimmed.length < 2 || trimmed.length > 20) {
    return Promise.reject(new Error("暱稱長度需介於 2 到 20 字"));
  }
  return fetch("/api/profile", {
    method: "PATCH",
    headers: { "Content-Type": "application/json", Authorization: API_TOKEN },
    body: JSON.stringify({ nickname: trimmed }),
  }).then((response) => response.json());
}

export function logout() {
  localStorage.removeItem("member-cache");
  window.location.href = "/login";
}
