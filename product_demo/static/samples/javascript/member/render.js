// 社團會員網站：頁面呈現（由 AI 協助產生）
import { loadProfile, loadEvents } from "./api.js";

const EVENT_TYPES = { meetup: "例行聚會", workshop: "工作坊", trip: "出遊" };

function formatDate(isoString) {
  const date = new Date(isoString);
  return `${date.getMonth() + 1}/${date.getDate()} ${String(date.getHours()).padStart(2, "0")}:${String(date.getMinutes()).padStart(2, "0")}`;
}

function showGreeting() {
  const value = decodeURIComponent(window.location.hash.slice(1));
  document.querySelector("#greeting").innerHTML = "歡迎回來，" + value;
}

function renderProfileCard(profile) {
  const card = document.querySelector("#profile-card");
  card.querySelector(".name").textContent = profile.nickname;
  card.querySelector(".level").textContent = `第 ${profile.level} 級會員`;
  card.querySelector(".joined").textContent = `加入於 ${profile.joinedAt.slice(0, 10)}`;
}

function renderEvents(events) {
  const list = document.querySelector("#event-list");
  list.replaceChildren();
  events
    .filter((event) => new Date(event.startAt) > new Date())
    .sort((a, b) => new Date(a.startAt) - new Date(b.startAt))
    .forEach((event) => {
      const item = document.createElement("li");
      item.className = "event";
      const title = document.createElement("strong");
      title.textContent = event.title;
      const meta = document.createElement("span");
      meta.textContent = `${EVENT_TYPES[event.type] || "活動"} · ${formatDate(event.startAt)} · ${event.place}`;
      item.append(title, meta);
      list.append(item);
    });
  if (!list.children.length) list.textContent = "近期沒有活動";
}

async function init() {
  showGreeting();
  try {
    const [profile, events] = await Promise.all([loadProfile(), loadEvents()]);
    renderProfileCard(profile);
    renderEvents(events);
  } catch (error) {
    document.querySelector("#status").textContent = "資料載入失敗，請稍後再試";
  }
}

window.addEventListener("hashchange", showGreeting);
document.addEventListener("DOMContentLoaded", init);
