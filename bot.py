import os
import time
import json
import logging
import sqlite3
import urllib.parse
import urllib.request
from threading import Thread
from datetime import datetime
from flask import Flask, jsonify, request, render_template_string
import telebot
from telebot.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    WebAppInfo,
)

# ================= লগিং ও সিকিউরিটি সেটআপ =================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger(__name__)

# ================= কনফিগারেশন =================
API_TOKEN = os.environ.get('BOT_TOKEN')

# আপনার প্রথম ও মূল অ্যাকাউন্ট (Alamin Vai Official)-এর অ্যাডমিন আইডি
ADMIN_ID = 8519245020
ADMIN_USERNAME = 'AlaminVaiofficial'  # @ ছাড়া শুদ্ধ ইউজারনেম

RENDER_URL = os.environ.get(
    'RENDER_EXTERNAL_URL', 'https://alaminvai-official-bot.onrender.com'
)

# আপনার প্রাইভেট প্যানেল/চ্যানেল লিংক
PRIVATE_PANEL_LINK = 'https://t.me/+CZ5oaGdlVggzNTU9'

# পাবলিক চ্যানেলসমূহ
CHANNELS = [
    ('@alaminvai201', 'https://t.me/alaminvai201'),
    ('@Drak_ZX_999', 'https://t.me/Drak_ZX_999'),
    ('@Zaki_Support_Hub', 'https://t.me/Zaki_Support_Hub'),
]
REG_LINK = 'https://cutt.ly/6yGurt9T'
PRIMEBD_LINK = 'https://primebdx.com/register?ref=PBMDJ9T'
FB_LINK = 'https://www.facebook.com/share/1Ai8TCyoWX/'
TELEGRAPH_LINK = 'https://telegra.ph/AlaminVai-20--%E0%A6%85%E0%A6%AB%E0%A6%B8%E0%A7%9F%E0%A6%B2-%E0%A6%86%E0%A6%B0%E0%A6%A8-%E0%A6%AA%E0%A6%B2%E0%A6%AF%E0%A6%9F%E0%A6%AB%E0%A6%B0%E0%A6%AE-12-28'  # <-- এখানে আপনার Telegra.ph লিংকটি বসান

DEFAULT_TASK_REWARD = 100
DEFAULT_REFER_BONUS = 48
DEFAULT_MIN_WITHDRAW = 300
MAX_WITHDRAW = 10000
REFER_COMMISSION = 10

TASKS = {
    '7as': {
        'title': '7AS Official Platform',
        'reward': 100,
        'link': REG_LINK,
        'note': 'রেজিস্ট্রেশন ও ডিপোজিট করে প্রোফাইল স্ক্রিনশট দিন।',
    },
    'primebd': {
        'title': 'Prime BD',
        'reward': 100,
        'link': PRIMEBD_LINK,
        'note': 'রেফার কোড: PBMDJ9T নিশ্চিত করে কাজ সম্পন্ন করুন।',
    },
}
# ==============================================

bot = telebot.TeleBot(API_TOKEN, threaded=True)
START_TIME = datetime.now()
app = Flask(__name__)

# ================= মিনি অ্যাপ (PrimeBD স্টাইল প্রিমিয়াম থিম + FingerprintJS) =================
MINI_APP_HTML = """
<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#fff9e6">
<title>Alamin Vai Official</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<!-- আকর্ষণীয় বাংলা ফন্ট (Hind Siliguri) -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&display=swap" rel="stylesheet">
<!-- Device Fingerprinting Library (ফ্রি CDN) -->
<script src="https://cdn.jsdelivr.net/npm/@fingerprintjs/fingerprintjs@3/dist/fp.min.js"></script>
<style>
  :root {
    --bg-cream: #fef9e7;
    --bg-soft-green: #ecfdf5;
    --green-main: #0f9d73;
    --green-dark: #0a7a58;
    --orange-main: #e67e00;
    --orange-light: #f59e0b;
    --text-dark: #1f2937;
    --text-muted: #6b7280;
    --card-white: #ffffff;
    --border-soft: #f3e8c8;
  }

  * {
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
  }

  body {
    font-family: 'Hind Siliguri', sans-serif;
    background: linear-gradient(180deg, #fffdf5 0%, #fef4cc 48%, #f8fafc 100%);
    color: var(--text-dark);
    margin: 0;
    padding: 0 0 85px 0;
    min-height: 100vh;
  }

  /* টপ হেডার (সাপোর্ট আইকন, লোগো ও নোটিফিকেশন বেল) */
  .top-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(8px);
    position: sticky;
    top: 0;
    z-index: 50;
    border-bottom: 1px solid #f1e8ce;
  }
  .icon-btn {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: #fff8e1;
    border: 1px solid #f5dfb0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    text-decoration: none;
    color: var(--orange-main);
    box-shadow: 0 2px 6px rgba(230, 126, 0, 0.08);
  }
  .brand-title {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 20px;
    font-weight: 700;
    color: var(--green-main);
  }
  .brand-badge {
    background: linear-gradient(90deg, #f59e0b, #ea580c);
    color: #fff;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 99px;
    font-weight: 700;
  }

  /* অফার ব্যানার */
  .promo-strip {
    background: #ffe89e;
    color: #4a3200;
    padding: 8px 14px;
    font-size: 13px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    border-bottom: 1px solid #f7d979;
  }
  .promo-pill {
    background: linear-gradient(90deg, #f59e0b, #d97706);
    color: #fff;
    padding: 2px 10px;
    border-radius: 99px;
    font-size: 11px;
    font-weight: 700;
    white-space: nowrap;
  }

  .notice-strip {
    background: #fff;
    margin: 10px 14px;
    padding: 8px 12px;
    border-radius: 12px;
    border: 1px solid #fde68a;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.5px;
    color: #92400e;
    box-shadow: 0 2px 8px rgba(0,0,0,0.03);
  }

  .container {
    padding: 0 14px;
  }

  /* হিরো ব্যালেন্স ও ওয়েলকাম কার্ড */
  .hero-card {
    background: linear-gradient(135deg, #fff9e6 0%, #fef0bd 100%);
    border: 1px solid #f3dc92;
    border-radius: 20px;
    padding: 20px 16px;
    text-align: center;
    margin-bottom: 14px;
    box-shadow: 0 8px 20px rgba(217, 119, 6, 0.12);
    position: relative;
    overflow: hidden;
  }
  .hero-pill {
    display: inline-block;
    background: linear-gradient(90deg, #f59e0b, #d97706);
    color: #fff;
    font-size: 12px;
    font-weight: 700;
    padding: 4px 14px;
    border-radius: 99px;
    margin-bottom: 8px;
  }
  .user-meta {
    font-size: 13px;
    color: #78350f;
    font-weight: 500;
  }
  .bal-amount {
    font-size: 32px;
    font-weight: 700;
    color: var(--green-dark);
    margin: 6px 0 4px;
    line-height: 1.2;
  }
  .sec-pill {
    display: inline-block;
    background: rgba(15, 157, 115, 0.12);
    color: var(--green-dark);
    font-size: 11.5px;
    font-weight: 600;
    padding: 3px 12px;
    border-radius: 99px;
    margin-top: 6px;
  }

  /* সাধারণ কার্ড */
  .card {
    background: var(--card-white);
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 14px;
    border: 1px solid #f1ead3;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.04);
  }
  h3 {
    margin: 0 0 12px 0;
    font-size: 17px;
    font-weight: 700;
    color: #111827;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  /* টাস্ক আইটেম */
  .task-item {
    background: linear-gradient(135deg, #fffdf7 0%, #fef6dc 100%);
    border: 1px solid #f5e1a4;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 12px;
  }
  .task-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .task-title {
    font-size: 16px;
    font-weight: 700;
    color: #111827;
  }
  .task-reward {
    background: var(--green-main);
    color: #fff;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 99px;
    white-space: nowrap;
  }
  .task-note {
    font-size: 13px;
    color: #4b5563;
    margin: 6px 0 10px;
    line-height: 1.4;
  }

  /* ইনপুট ও ফর্ম */
  label {
    display: block;
    font-size: 13.5px;
    font-weight: 600;
    margin: 10px 0 5px;
    color: #374151;
  }
  input, select {
    width: 100%;
    padding: 12px 14px;
    border-radius: 12px;
    border: 1.5px solid #e5e7eb;
    background: #fafafa;
    color: #111827;
    font-family: 'Hind Siliguri', sans-serif;
    font-size: 14.5px;
    outline: none;
    transition: border-color 0.2s;
  }
  input:focus, select:focus {
    border-color: var(--green-main);
    background: #fff;
  }

  /* বাটনসমূহ (PrimeBD স্টাইল) */
  button, a.btn {
    display: block;
    width: 100%;
    text-align: center;
    text-decoration: none;
    padding: 13px 16px;
    margin-top: 10px;
    border: none;
    border-radius: 99px;
    font-family: 'Hind Siliguri', sans-serif;
    font-weight: 700;
    font-size: 15.5px;
    cursor: pointer;
    color: #fff;
    background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%);
    box-shadow: 0 6px 14px rgba(217, 119, 6, 0.28);
    transition: transform 0.12s ease;
  }
  button:active, a.btn:active {
    transform: scale(0.98);
  }
  button.green, a.btn.green {
    background: linear-gradient(90deg, #10b981 0%, #059669 100%);
    box-shadow: 0 6px 14px rgba(16, 185, 129, 0.28);
  }
  a.btn.guide {
    background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%);
    box-shadow: 0 6px 14px rgba(37, 99, 235, 0.22);
    font-size: 14px;
    padding: 10px 14px;
  }

  /* পেমেন্ট মেথড লিস্ট */
  .pay-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 6px;
  }
  .pay-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #fafafa;
    border: 1.5px solid #e5e7eb;
    padding: 11px 14px;
    border-radius: 12px;
    cursor: pointer;
    font-weight: 600;
    color: #1f2937;
  }
  .pay-item.selected {
    border-color: var(--green-main);
    background: #ecfdf5;
    color: var(--green-dark);
  }

  /* মেসেজ বক্স */
  .msg {
    margin-top: 12px;
    padding: 11px 14px;
    border-radius: 12px;
    font-size: 13.5px;
    font-weight: 600;
    display: none;
  }
  .msg.ok {
    background: #d1fae5;
    color: #065f46;
    border: 1px solid #6ee7b7;
    display: block;
  }
  .msg.err {
    background: #fee2e2;
    color: #991b1b;
    border: 1px solid #fca5a5;
    display: block;
  }

  .hidden { display: none !important; }

  /* ব্লকড স্ক্রিন */
  .block-screen {
    background: #fef2f2;
    border: 2px solid #ef4444;
    color: #991b1b;
    padding: 24px 18px;
    border-radius: 20px;
    text-align: center;
    margin: 40px 14px;
    box-shadow: 0 8px 20px rgba(239, 68, 68, 0.15);
  }

  /* বটম নেভিগেশন বার (মাঝখানে ভাসমান সবুজ Task বাটনসহ) */
  .bottom-nav {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: #ffffff;
    border-top: 1px solid #eee6ce;
    display: flex;
    align-items: center;
    justify-content: space-around;
    padding: 8px 6px 10px;
    z-index: 60;
    box-shadow: 0 -4px 16px rgba(0,0,0,0.06);
  }
  .nav-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    font-size: 11.5px;
    font-weight: 600;
    color: #6b7280;
    cursor: pointer;
    flex: 1;
  }
  .nav-item .nav-ico {
    font-size: 19px;
  }
  .nav-item.active {
    color: var(--orange-main);
  }
  .nav-center {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    cursor: pointer;
    margin-top: -28px;
  }
  .nav-center-btn {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: #fff;
    font-size: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 4px solid #fff;
    box-shadow: 0 6px 16px rgba(15, 157, 115, 0.35);
  }
  .nav-center span {
    font-size: 11.5px;
    font-weight: 700;
    color: var(--green-dark);
    margin-top: 2px;
  }
</style>
</head>
<body>

<!-- ব্লকড ওয়ার্নিং স্ক্রিন -->
<div id="blockOverlay" class="block-screen hidden">
  <div style="font-size:44px; margin-bottom:8px;">⛔</div>
  <h2 style="margin:0 0 8px; font-size:22px;">অ্যাকাউন্ট ব্লক করা হয়েছে!</h2>
  <p id="blockReasonText" style="margin:0 0 10px; font-size:15px;">একই ডিভাইস বা IP থেকে একাধিক অ্যাকাউন্ট খোলা নিষিদ্ধ।</p>
  <p style="font-size:12.5px; color:#b91c1c;">ভুলবশত ব্লক হলে অ্যাডমিনের সাথে যোগাযোগ করুন।</p>
</div>

<div id="mainAppContent">
  <!-- টপ হেডার -->
  <div class="top-header">
    <a class="icon-btn" href="https://t.me/{{ admin_username }}" target="_blank" title="সাপোর্ট">🎧</a>
    <div class="brand-title">
      <span>AlaminVai</span>
      <span class="brand-badge">2.0</span>
    </div>
    <div class="icon-btn" onclick="alert('⚠️ একই ডিভাইস থেকে একাধিক অ্যাকাউন্ট খোলা যাবে না!')" title="নোটিশ">🔔</div>
  </div>

  <!-- প্রোমো ব্যানার -->
  <div class="promo-strip">
    <span class="promo-pill">⚡ VIP OFFER</span>
    <span style="flex:1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">প্রতিদিন টাস্ক পূরণ করে আনলিমিটেড আয় করুন!</span>
  </div>

  <div class="notice-strip">
    <span>⚠️ দৈনিক আয় করতে নিচের টাস্কগুলো সম্পন্ন করুন।</span>
    <span style="font-weight:700; color:var(--green-main); cursor:pointer;" onclick="showTab('taskTab', 'navTask')">Start →</span>
  </div>

  <div class="container">
    <!-- হিরো ব্যালেন্স কার্ড -->
    <div class="hero-card">
      <div class="hero-pill">👑 অফিসিয়াল আর্নিং প্ল্যাটফর্ম</div>
      <div class="user-meta" id="userInfo">লোড হচ্ছে...</div>
      <div class="bal-amount" id="balDisplay">৳ 0</div>
      <div style="font-size:12.5px; color:#92400e;">মোট বর্তমান ব্যালেন্স</div>
      <div class="sec-pill" id="secBadge">🛡 সিকিউরিটি যাচাই হচ্ছে...</div>
    </div>

    <!-- টাস্ক ও কাজ ট্যাব -->
    <div id="taskTab">
      <div class="card">
        <h3>🌟 আজকের কাজসমূহ</h3>

        <div class="task-item">
          <div class="task-head">
            <div class="task-title">১. 7AS Official Platform</div>
            <div class="task-reward">৳ 100</div>
          </div>
          <div class="task-note">রেজিস্ট্রেশন ও ডিপোজিট সম্পন্ন করে নিচের ফর্মে স্ক্রিনশট জমা দিন।</div>
          <a class="btn" href="{{ reg_link }}" target="_blank">⚡ 7AS ওপেন / রেজিস্ট্রেশন করুন</a>
        </div>

        <div class="task-item">
          <div class="task-head">
            <div class="task-title">২. Prime BD</div>
            <div class="task-reward">৳ 100</div>
          </div>
          <div class="task-note">রেফার কোড: <b>PBMDJ9T</b> নিশ্চিত করে রেজিস্ট্রেশন ও ডিপোজিট করুন।</div>
          <a class="btn" href="{{ primebd_link }}" target="_blank">⚡ Prime BD ওপেন / রেজিস্ট্রেশন করুন</a>
        </div>

        <a class="btn guide" href="{{ telegraph_link }}" target="_blank">📄 বিস্তারিত গাইড ও নিয়মাবলি (Telegra.ph)</a>
        <a class="btn guide" style="background: linear-gradient(90deg, #1877f2 0%, #0d65d9 100%);" href="{{ fb_link }}" target="_blank">🌐 আমাদের অফিসিয়াল ফেসবুক পেজ ফলো করুন</a>
      </div>

      <div class="card">
        <h3>📸 কাজ শেষ হলে এখানে জমা দিন</h3>
        <label>টাস্ক নির্বাচন করুন</label>
        <select id="taskKey">
          <option value="7as">7AS Official Platform (100 টাকা)</option>
          <option value="primebd">Prime BD (100 টাকা)</option>
        </select>

        <label>ওয়েবসাইট UID অথবা ইউজারনেম (যেকোনো একটি)</label>
        <input type="text" id="siteUid" placeholder="ওয়েবসাইট UID লিখুন (ঐচ্ছিক)">
        <input type="text" id="siteUsername" style="margin-top:8px;" placeholder="অথবা ইউজারনেম লিখুন (ঐচ্ছিক)">

        <label>ডিপোজিটসহ প্রোফাইল স্ক্রিনশট *</label>
        <input type="file" id="screenshot" accept="image/*">

        <button class="green" onclick="submitTask()">🚀 টাস্ক জমা দিন</button>
        <div id="taskMsg" class="msg"></div>
      </div>
    </div>

    <!-- উত্তোলন ট্যাব -->
    <div id="wdTab" class="card hidden">
      <h3>💸 উত্তোলন (Withdraw)</h3>
      <div style="font-size:13px; color:#6b7280; margin-bottom:10px;">সর্বনিম্ন: <b>{{ min_wd }} টাকা</b> | সর্বোচ্চ: <b>10,000 টাকা</b></div>

      <label>পেমেন্ট মাধ্যম নির্বাচন করুন</label>
      <div class="pay-list">
        <div class="pay-item selected" onclick="selectMethod('bKash (বিকাশ)', this)">
          <span>💗 বিকাশ (bKash)</span>
          <span class="check-mark">✅</span>
        </div>
        <div class="pay-item" onclick="selectMethod('Nagad (নগদ)', this)">
          <span>🧡 নগদ (Nagad)</span>
          <span class="check-mark">⬜</span>
        </div>
        <div class="pay-item" onclick="selectMethod('Rocket (রকেট)', this)">
          <span>💜 রকেট (Rocket)</span>
          <span class="check-mark">⬜</span>
        </div>
      </div>

      <label>আপনার বিকাশ / নগদ / রকেট নম্বর</label>
      <input type="text" id="wdNumber" placeholder="যেমন: 017XXXXXXXX">

      <label>উত্তোলনের পরিমাণ (টাকা)</label>
      <input type="number" id="wdAmount" placeholder="যেমন: 300">

      <button class="green" onclick="submitWithdraw()">💸 উত্তোলন রিকোয়েস্ট পাঠান</button>
      <div id="wdMsg" class="msg"></div>
    </div>
  </div>

  <!-- বটম নেভিগেশন বার -->
  <div class="bottom-nav">
    <div class="nav-item active" id="navHome" onclick="showTab('taskTab', 'navHome')">
      <div class="nav-ico">🏠</div>
      <div>হোম</div>
    </div>
    <div class="nav-item" id="navWd" onclick="showTab('wdTab', 'navWd')">
      <div class="nav-ico">👛</div>
      <div>উইথড্র</div>
    </div>
    <div class="nav-center" id="navTask" onclick="showTab('taskTab', 'navTask')">
      <div class="nav-center-btn">💼</div>
      <span>টাস্ক</span>
    </div>
    <div class="nav-item" onclick="window.open('https://t.me/{{ admin_username }}', '_blank')">
      <div class="nav-ico">🎧</div>
      <div>সাপোর্ট</div>
    </div>
    <div class="nav-item" onclick="loadBalance()">
      <div class="nav-ico">🔄</div>
      <div>রিফ্রেশ</div>
    </div>
  </div>
</div>

<script>
  const tg = window.Telegram.WebApp;
  tg.expand();
  const tgUser = tg.initDataUnsafe && tg.initDataUnsafe.user ? tg.initDataUnsafe.user : { id: 0, first_name: 'Guest', username: '' };
  document.getElementById('userInfo').innerText = tgUser.first_name + ' (ID: ' + tgUser.id + ')';

  const urlParams = new URLSearchParams(window.location.search);
  const refSource = urlParams.get('ref') || (tgUser.id ? 'Telegram Mini App' : 'Direct Link');

  let selectedMethod = 'bKash (বিকাশ)';
  let deviceFingerprint = 'unknown_fp';

  function selectMethod(method, el) {
    selectedMethod = method;
    document.querySelectorAll('.pay-item').forEach(item => {
      item.classList.remove('selected');
      item.querySelector('.check-mark').innerText = '⬜';
    });
    el.classList.add('selected');
    el.querySelector('.check-mark').innerText = '✅';
  }

  function showTab(tabId, navId) {
    document.getElementById('taskTab').classList.add('hidden');
    document.getElementById('wdTab').classList.add('hidden');
    document.getElementById(tabId).classList.remove('hidden');

    document.querySelectorAll('.nav-item').forEach(t => t.classList.remove('active'));
    const navEl = document.getElementById(navId);
    if (navEl && navEl.classList.contains('nav-item')) {
      navEl.classList.add('active');
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function showBlockedUI(reason) {
    document.getElementById('mainAppContent').classList.add('hidden');
    document.getElementById('blockOverlay').classList.remove('hidden');
    document.getElementById('blockReasonText').innerText = reason;
  }

  async function initSecurityCheck() {
    try {
      const fp = await FingerprintJS.load();
      const result = await fp.get();
      deviceFingerprint = result.visitorId;
    } catch (e) {
      deviceFingerprint = 'fallback_' + screen.width + 'x' + screen.height + '_' + (navigator.platform || 'os');
    }

    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'Unknown';
    const scr = screen.width + 'x' + screen.height;
    const ua = navigator.userAgent;

    fetch('/api/security_check', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        tg_id: tgUser.id,
        tg_name: tgUser.first_name || 'Guest',
        tg_username: tgUser.username || '',
        fingerprint: deviceFingerprint,
        ref_source: refSource,
        timezone: tz,
        screen_size: scr,
        user_agent: ua
      })
    })
    .then(r => r.json())
    .then(d => {
      if (d.blocked) {
        showBlockedUI(d.reason);
      } else {
        document.getElementById('secBadge').innerText = '✅ ভেরিফায়েড ডিভাইস ও নিরাপদ সংযোগ';
        loadBalance();
      }
    })
    .catch(() => {
      document.getElementById('secBadge').innerText = '🛡 সিকিউরিটি সক্রিয়';
      loadBalance();
    });
  }

  function loadBalance() {
    if (!tgUser.id) return;
    fetch('/api/user?user_id=' + tgUser.id)
      .then(r => r.json())
      .then(d => {
        document.getElementById('balDisplay').innerText = '৳ ' + (d.balance || 0);
      });
  }

  initSecurityCheck();

  function submitTask() {
    const msgBox = document.getElementById('taskMsg');
    const uid = document.getElementById('siteUid').value.trim();
    const uname = document.getElementById('siteUsername').value.trim();
    const taskKey = document.getElementById('taskKey').value;
    const fileInput = document.getElementById('screenshot');

    if ((!uid && !uname) || !fileInput.files.length) {
      msgBox.className = 'msg err';
      msgBox.innerText = '⚠️ অনুগ্রহ করে UID অথবা ইউজারনেম (যেকোনো একটি) এবং স্ক্রিনশট দিন!';
      return;
    }

    const formData = new FormData();
    formData.append('tg_id', tgUser.id);
    formData.append('tg_name', tgUser.first_name || '');
    formData.append('tg_username', tgUser.username || '');
    formData.append('task_key', taskKey);
    formData.append('site_uid', uid || 'দেওয়া হয়নি');
    formData.append('site_username', uname || 'দেওয়া হয়নি');
    formData.append('fingerprint', deviceFingerprint);
    formData.append('photo', fileInput.files[0]);

    msgBox.className = 'msg ok';
    msgBox.innerText = '⏳ জমা হচ্ছে, অনুগ্রহ করে অপেক্ষা করুন...';

    fetch('/api/submit_task', { method: 'POST', body: formData })
      .then(r => r.json())
      .then(d => {
        if (d.blocked) {
          showBlockedUI(d.message);
          return;
        }
        if (d.ok) {
          msgBox.className = 'msg ok';
          msgBox.innerText = '✅ ' + d.message;
          document.getElementById('siteUid').value = '';
          document.getElementById('siteUsername').value = '';
          fileInput.value = '';
        } else {
          msgBox.className = 'msg err';
          msgBox.innerText = '❌ ' + d.message;
        }
      })
      .catch(() => {
        msgBox.className = 'msg err';
        msgBox.innerText = '❌ সার্ভার সমস্যা, আবার চেষ্টা করুন।';
      });
  }

  function submitWithdraw() {
    const msgBox = document.getElementById('wdMsg');
    const number = document.getElementById('wdNumber').value.trim();
    const amount = parseInt(document.getElementById('wdAmount').value || '0');

    if (!number || amount <= 0) {
      msgBox.className = 'msg err';
      msgBox.innerText = '⚠️ সঠিক নম্বর এবং পরিমাণ লিখুন!';
      return;
    }

    fetch('/api/withdraw', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        tg_id: tgUser.id,
        method: selectedMethod,
        number: number,
        amount: amount,
        fingerprint: deviceFingerprint
      })
    })
    .then(r => r.json())
    .then(d => {
      if (d.ok) {
        msgBox.className = 'msg ok';
        msgBox.innerText = '✅ ' + d.message;
        document.getElementById('wdNumber').value = '';
        document.getElementById('wdAmount').value = '';
        loadBalance();
      } else {
        msgBox.className = 'msg err';
        msgBox.innerText = '❌ ' + d.message;
      }
    });
  }
</script>
</body>
</html>
"""


# ================= ডেটাবেস সেটআপ =================
def init_db():
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    name TEXT,
                    username TEXT,
                    earning_bal INTEGER DEFAULT 0,
                    refer_bal INTEGER DEFAULT 0,
                    processing_bal INTEGER DEFAULT 0,
                    withdrawn_bal INTEGER DEFAULT 0,
                    refers INTEGER DEFAULT 0,
                    verified_refers INTEGER DEFAULT 0,
                    referred_by INTEGER,
                    lang TEXT DEFAULT 'bn',
                    ip_address TEXT DEFAULT '',
                    device_id TEXT DEFAULT '',
                    device_name TEXT DEFAULT '',
                    isp TEXT DEFAULT '',
                    country TEXT DEFAULT '',
                    city TEXT DEFAULT '',
                    timezone TEXT DEFAULT '',
                    os_name TEXT DEFAULT '',
                    browser_name TEXT DEFAULT '',
                    proxy_status TEXT DEFAULT 'No',
                    vpn_status TEXT DEFAULT 'No',
                    screen_size TEXT DEFAULT '',
                    ref_source TEXT DEFAULT '',
                    visit_count INTEGER DEFAULT 0,
                    is_blocked INTEGER DEFAULT 0,
                    block_reason TEXT DEFAULT ''
                )""")
    for col, definition in [
        ('username', 'TEXT'),
        ('earning_bal', 'INTEGER DEFAULT 0'),
        ('refer_bal', 'INTEGER DEFAULT 0'),
        ('processing_bal', 'INTEGER DEFAULT 0'),
        ('withdrawn_bal', 'INTEGER DEFAULT 0'),
        ('verified_refers', 'INTEGER DEFAULT 0'),
        ('lang', "TEXT DEFAULT 'bn'"),
        ('ip_address', "TEXT DEFAULT ''"),
        ('device_id', "TEXT DEFAULT ''"),
        ('device_name', "TEXT DEFAULT ''"),
        ('isp', "TEXT DEFAULT ''"),
        ('country', "TEXT DEFAULT ''"),
        ('city', "TEXT DEFAULT ''"),
        ('timezone', "TEXT DEFAULT ''"),
        ('os_name', "TEXT DEFAULT ''"),
        ('browser_name', "TEXT DEFAULT ''"),
        ('proxy_status', "TEXT DEFAULT 'No'"),
        ('vpn_status', "TEXT DEFAULT 'No'"),
        ('screen_size', "TEXT DEFAULT ''"),
        ('ref_source', "TEXT DEFAULT ''"),
        ('visit_count', 'INTEGER DEFAULT 0'),
        ('is_blocked', 'INTEGER DEFAULT 0'),
        ('block_reason', "TEXT DEFAULT ''"),
    ]:
        try:
            c.execute(f'ALTER TABLE users ADD COLUMN {col} {definition}')
        except Exception:
            pass

    # লিংক থেকে প্রতিটি ভিজিট ১, ২, ৩ করে কাউন্ট করার টেবিল
    c.execute("""CREATE TABLE IF NOT EXISTS link_visits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tg_id INTEGER,
                    tg_name TEXT,
                    ip_address TEXT,
                    device_id TEXT,
                    device_name TEXT,
                    os_name TEXT,
                    browser_name TEXT,
                    country TEXT,
                    city TEXT,
                    isp TEXT,
                    ref_source TEXT,
                    visited_at TEXT
                )""")

    c.execute("""CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value INTEGER
                )""")
    c.execute(
        "INSERT OR IGNORE INTO settings (key, value) VALUES ('task_reward', ?)",
        (DEFAULT_TASK_REWARD,),
    )
    c.execute(
        "INSERT OR IGNORE INTO settings (key, value) VALUES ('refer_bonus', ?)",
        (DEFAULT_REFER_BONUS,),
    )
    c.execute(
        "INSERT OR IGNORE INTO settings (key, value) VALUES ('min_withdraw', ?)",
        (DEFAULT_MIN_WITHDRAW,),
    )
    c.execute("""CREATE TABLE IF NOT EXISTS task_submissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    tg_name TEXT,
                    tg_username TEXT,
                    task_title TEXT,
                    site_uid TEXT,
                    site_username TEXT,
                    reward INTEGER,
                    photo_file_id TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT
                )""")
    c.execute("""CREATE TABLE IF NOT EXISTS withdrawals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    method TEXT,
                    number TEXT,
                    amount INTEGER,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT
                )""")
    conn.commit()
    conn.close()


init_db()


# ================= IP, Device Name ও VPN সিকিউরিটি ফাংশন =================
def get_client_ip(req):
    forwarded = req.headers.get('X-Forwarded-For', '')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return req.remote_addr or 'Unknown'


def parse_user_agent(ua):
    ua_l = (ua or '').lower()
    os_name = 'Unknown'
    device_name = 'Unknown Device'

    if 'android' in ua_l:
        os_name = 'Android'
        device_name = 'Android Phone'
    elif 'iphone' in ua_l:
        os_name = 'iOS'
        device_name = 'iPhone'
    elif 'ipad' in ua_l:
        os_name = 'iOS'
        device_name = 'iPad'
    elif 'windows' in ua_l:
        os_name = 'Windows'
        device_name = 'Windows PC'
    elif 'mac os' in ua_l:
        os_name = 'macOS'
        device_name = 'Mac Computer'
    elif 'linux' in ua_l:
        os_name = 'Linux'
        device_name = 'Linux PC'

    browser = 'Unknown'
    if 'edg/' in ua_l:
        browser = 'Edge'
    elif 'chrome/' in ua_l:
        browser = 'Chrome'
    elif 'firefox/' in ua_l:
        browser = 'Firefox'
    elif 'safari/' in ua_l and 'chrome/' not in ua_l:
        browser = 'Safari'
    elif 'telegram' in ua_l:
        browser = 'Telegram WebView'
    return os_name, browser, device_name


def check_vpn_info(ip):
    if not ip or ip in ['127.0.0.1', '::1', 'Unknown']:
        return {
            'is_vpn': False, 'country': 'Local', 'city': 'Local',
            'isp': 'Local', 'timezone': 'Asia/Dhaka',
            'proxy': 'No', 'vpn': 'No'
        }
    try:
        url = f'http://ip-api.com/json/{ip}?fields=status,country,city,isp,timezone,proxy,hosting'
        with urllib.request.urlopen(url, timeout=4) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            is_proxy = bool(data.get('proxy'))
            is_hosting = bool(data.get('hosting'))
            return {
                'is_vpn': is_proxy or is_hosting,
                'country': data.get('country', 'Unknown'),
                'city': data.get('city', 'Unknown'),
                'isp': data.get('isp', 'Unknown'),
                'timezone': data.get('timezone', 'Unknown'),
                'proxy': 'Yes' if is_proxy else 'No',
                'vpn': 'Yes' if is_hosting else 'No',
            }
    except Exception:
        return {
            'is_vpn': False, 'country': 'Unknown', 'city': 'Unknown',
            'isp': 'Unknown', 'timezone': 'Unknown',
            'proxy': 'No', 'vpn': 'No'
        }


def log_link_visit(tg_id, tg_name, ip, device_id, device_name, os_name, browser_name, vpn_info, ref_source):
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute(
        '''INSERT INTO link_visits
           (tg_id, tg_name, ip_address, device_id, device_name, os_name, browser_name, country, city, isp, ref_source, visited_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (
            tg_id, tg_name, ip, device_id, device_name, os_name, browser_name,
            vpn_info['country'], vpn_info['city'], vpn_info['isp'], ref_source,
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        ),
    )
    visit_number = c.lastrowid
    if tg_id:
        c.execute('UPDATE users SET visit_count = COALESCE(visit_count, 0) + 1 WHERE user_id=?', (tg_id,))
    conn.commit()
    conn.close()

    if tg_id != ADMIN_ID:
        try:
            bot.send_message(
                ADMIN_ID,
                f'👁 **নতুন ভিজিট কাউন্ট: #{visit_number}**\n'
                f'👤 ইউজার: {tg_name} (`{tg_id}`)\n'
                f'🌐 IP: `{ip}` ({vpn_info["city"]} / {vpn_info["country"]})\n'
                f'📱 ডিভাইস: **{device_name}** ({os_name} / {browser_name})\n'
                f'🔑 Device ID: `{(device_id or "")[:12]}`\n'
                f'🔗 সোর্স: {ref_source}',
                parse_mode='Markdown',
            )
        except Exception:
            pass
    return visit_number


def verify_and_log_device(user_id, name, username, ip, device_id, ref_source='Mini App'):
    if user_id == ADMIN_ID:
        return {'blocked': False, 'reason': ''}

    vpn_info = check_vpn_info(ip)
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    existing_user = c.fetchone()

    if existing_user and existing_user['is_blocked'] == 1:
        reason = existing_user['block_reason'] or 'অ্যাডমিন বা সিস্টেম কর্তৃক ব্লক করা হয়েছে।'
        conn.close()
        return {'blocked': True, 'reason': reason}

    if vpn_info['is_vpn']:
        reason = 'VPN বা Proxy ব্যবহার করে অ্যাকাউন্ট খোলা যাবে না! দয়া করে VPN বন্ধ করুন।'
        if existing_user:
            c.execute(
                '''UPDATE users SET ip_address=?, device_id=?, isp=?, country=?, city=?,
                   timezone=?, proxy_status=?, vpn_status=? WHERE user_id=?''',
                (ip, device_id, vpn_info['isp'], vpn_info['country'], vpn_info['city'],
                 vpn_info['timezone'], vpn_info['proxy'], vpn_info['vpn'], user_id),
            )
            conn.commit()
        conn.close()
        return {'blocked': True, 'reason': reason}

    c.execute(
        '''SELECT user_id, name FROM users
           WHERE user_id != ? AND user_id != ?
           AND (
               (ip_address = ? AND ip_address != '' AND ip_address != '127.0.0.1' AND ip_address != 'Unknown')
               OR (device_id = ? AND device_id != '' AND device_id != 'unknown_fp')
           ) LIMIT 1''',
        (user_id, ADMIN_ID, ip, device_id),
    )
    dup = c.fetchone()

    if dup:
        block_msg = f'একই ডিভাইস বা IP ({ip}) দিয়ে আগে থেকেই অন্য অ্যাকাউন্ট (ID: {dup["user_id"]}) রয়েছে।'
        if existing_user:
            c.execute(
                '''UPDATE users SET ip_address=?, device_id=?, isp=?, country=?, city=?,
                   timezone=?, proxy_status=?, vpn_status=?, ref_source=?,
                   is_blocked=1, block_reason=? WHERE user_id=?''',
                (ip, device_id, vpn_info['isp'], vpn_info['country'], vpn_info['city'],
                 vpn_info['timezone'], vpn_info['proxy'], vpn_info['vpn'], ref_source, block_msg, user_id),
            )
        else:
            c.execute(
                '''INSERT INTO users (user_id, name, username, ip_address, device_id, isp, country, city,
                   timezone, proxy_status, vpn_status, ref_source, is_blocked, block_reason)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)''',
                (user_id, name, username or '', ip, device_id, vpn_info['isp'], vpn_info['country'],
                 vpn_info['city'], vpn_info['timezone'], vpn_info['proxy'], vpn_info['vpn'], ref_source, block_msg),
            )
        conn.commit()
        conn.close()

        try:
            bot.send_message(
                ADMIN_ID,
                f'🚨 **মাল্টি-অ্যাকাউন্ট ধরা পড়েছে ও ব্লক করা হয়েছে!**\n\n'
                f'👤 ইউজার: {name} (`{user_id}`)\n'
                f'🌐 IP: `{ip}` ({vpn_info["city"]} / {vpn_info["country"]})\n'
                f'📡 ISP: {vpn_info["isp"]}\n'
                f'📱 Device ID: `{device_id[:16]}`\n'
                f'🔗 সোর্স: {ref_source}\n'
                f'⚠️ পূর্বের অ্যাকাউন্ট: `{dup["user_id"]}`\n\n'
                f'আনব্লক করতে: `/unblock {user_id}`',
                parse_mode='Markdown',
            )
        except Exception:
            pass

        return {'blocked': True, 'reason': 'একই ডিভাইস বা IP থেকে একাধিক অ্যাকাউন্ট খোলা নিষিদ্ধ! আপনার অ্যাকাউন্টটি ব্লক করা হয়েছে।'}

    if existing_user:
        c.execute(
            '''UPDATE users SET ip_address=?, device_id=?, isp=?, country=?, city=?,
               timezone=?, proxy_status=?, vpn_status=?, ref_source=? WHERE user_id=?''',
            (ip, device_id, vpn_info['isp'], vpn_info['country'], vpn_info['city'],
             vpn_info['timezone'], vpn_info['proxy'], vpn_info['vpn'], ref_source, user_id),
        )
    else:
        c.execute(
            '''INSERT INTO users (user_id, name, username, ip_address, device_id, isp, country, city,
               timezone, proxy_status, vpn_status, ref_source)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (user_id, name, username or '', ip, device_id, vpn_info['isp'], vpn_info['country'],
             vpn_info['city'], vpn_info['timezone'], vpn_info['proxy'], vpn_info['vpn'], ref_source),
        )
    conn.commit()
    conn.close()
    return {'blocked': False, 'reason': ''}


def get_setting(key):
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('SELECT value FROM settings WHERE key=?', (key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else 0


def set_setting(key, value):
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('UPDATE settings SET value=? WHERE key=?', (int(value), key))
    conn.commit()
    conn.close()


def register_user(user_id, name, username=None, ref_id=None):
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('SELECT user_id FROM users WHERE user_id=?', (user_id,))
    if not c.fetchone():
        c.execute(
            'INSERT INTO users (user_id, name, username, referred_by)'
            ' VALUES (?, ?, ?, ?)',
            (user_id, name, username or '', ref_id),
        )
        if ref_id and ref_id != user_id:
            bonus = get_setting('refer_bonus')
            c.execute(
                'UPDATE users SET refer_bal = refer_bal + ?, refers = refers + 1,'
                ' verified_refers = verified_refers + 1 WHERE user_id=?',
                (bonus, ref_id),
            )
            try:
                bot.send_message(
                    ref_id,
                    f'🎉 অভিনন্দন! নতুন রেফার জয়েন করেছে। আপনি **{bonus} টাকা** বোনাস পেয়েছেন!',
                    parse_mode='Markdown',
                )
            except Exception:
                pass
    else:
        c.execute(
            'UPDATE users SET name=?, username=? WHERE user_id=?',
            (name, username or '', user_id),
        )
    conn.commit()
    conn.close()


def get_user(user_id):
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def get_lang(user_id):
    u = get_user(user_id)
    return u['lang'] if u and u.get('lang') else 'bn'


def set_lang(user_id, lang):
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('UPDATE users SET lang=? WHERE user_id=?', (lang, user_id))
    conn.commit()
    conn.close()


def get_total_bal(u):
    return (u.get('earning_bal') or 0) + (u.get('refer_bal') or 0)


def is_subscribed(user_id):
    for ch_username, _ in CHANNELS:
        try:
            status = bot.get_chat_member(ch_username, user_id).status
            if status not in ['member', 'administrator', 'creator']:
                return False
        except Exception:
            return False
    return True


def security_watchdog():
    while True:
        time.sleep(3600)
        uptime = str(datetime.now() - START_TIME).split('.')[0]
        logger.info(f'[SECURITY WATCHDOG] Bot healthy. Uptime: {uptime}')


def start_watchdog():
    t = Thread(target=security_watchdog, daemon=True)
    t.start()


# ================= Flask ওয়েব এন্ডপয়েন্ট =================
@app.route('/')
def home():
    return 'Alamin Vai Official Bot is Running 24/7 with PrimeBD-Style Mini App!'


@app.route('/webapp')
def webapp():
    return render_template_string(
        MINI_APP_HTML,
        min_wd=get_setting('min_withdraw'),
        reg_link=REG_LINK,
        primebd_link=PRIMEBD_LINK,
        fb_link=FB_LINK,
        telegraph_link=TELEGRAPH_LINK,
        admin_username=ADMIN_USERNAME,
    )


@app.route('/api/security_check', methods=['POST'])
def api_security_check():
    try:
        data = request.get_json() or {}
        tg_id = int(data.get('tg_id', 0))
        tg_name = data.get('tg_name', 'Guest')
        tg_username = data.get('tg_username', '')
        fingerprint = data.get('fingerprint', 'unknown_fp')
        ref_source = data.get('ref_source', 'Mini App')
        tz = data.get('timezone', '')
        scr = data.get('screen_size', '')
        ua = data.get('user_agent', '')
        os_name, browser_name, device_name = parse_user_agent(ua)
        ip = get_client_ip(request)
        v_info = check_vpn_info(ip)

        log_link_visit(tg_id, tg_name, ip, fingerprint, device_name, os_name, browser_name, v_info, ref_source)

        if tg_id == 0:
            return jsonify({'blocked': False, 'reason': ''})

        res = verify_and_log_device(tg_id, tg_name, tg_username, ip, fingerprint, ref_source)

        conn = sqlite3.connect('bot_data.db', check_same_thread=False)
        c = conn.cursor()
        c.execute(
            '''UPDATE users SET city=?, timezone=?, os_name=?, browser_name=?, device_name=?,
               proxy_status=?, vpn_status=?, screen_size=? WHERE user_id=?''',
            (v_info['city'], tz or v_info['timezone'], os_name, browser_name, device_name,
             v_info['proxy'], v_info['vpn'], scr, tg_id),
        )
        conn.commit()
        conn.close()

        return jsonify(res)
    except Exception as e:
        logger.error(f'Security check error: {e}')
        return jsonify({'blocked': False, 'reason': ''})


@app.route('/api/user')
def api_user():
    uid = request.args.get('user_id', type=int)
    u = get_user(uid) if uid else None
    return jsonify({'balance': get_total_bal(u) if u else 0})


@app.route('/api/submit_task', methods=['POST'])
def api_submit_task():
    try:
        tg_id = int(request.form.get('tg_id', '0'))
        tg_name = request.form.get('tg_name', 'User')
        tg_username = request.form.get('tg_username', '')
        task_key = request.form.get('task_key', '7as')
        site_uid = request.form.get('site_uid', 'দেওয়া হয়নি').strip()
        site_username = request.form.get('site_username', 'দেওয়া হয়নি').strip()
        fingerprint = request.form.get('fingerprint', 'unknown_fp')
        ip = get_client_ip(request)
        photo = request.files.get('photo')

        sec = verify_and_log_device(tg_id, tg_name, tg_username, ip, fingerprint, 'Task Submit')
        if sec['blocked']:
            return jsonify({'ok': False, 'blocked': True, 'message': sec['reason']})

        if not photo or (site_uid == 'দেওয়া হয়নি' and site_username == 'দেওয়া হয়নি'):
            return jsonify({
                'ok': False,
                'message': 'UID অথবা ইউজারনেম এবং স্ক্রিনশট আবশ্যক!',
            })

        t = TASKS.get(task_key, TASKS['7as'])
        reward = t.get('reward', get_setting('task_reward'))

        sent = bot.send_photo(
            ADMIN_ID, photo, caption='⏳ টাস্ক প্রসেসিং হচ্ছে...'
        )
        file_id = sent.photo[-1].file_id

        conn = sqlite3.connect('bot_data.db', check_same_thread=False)
        c = conn.cursor()
        c.execute(
            """INSERT INTO task_submissions
            (user_id, tg_name, tg_username, task_title, site_uid, site_username, reward, photo_file_id, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)""",
            (
                tg_id,
                tg_name,
                tg_username,
                t['title'],
                site_uid,
                site_username,
                reward,
                file_id,
                datetime.now().strftime('%Y-%m-%d %H:%M'),
            ),
        )
        sub_id = c.lastrowid
        conn.commit()
        conn.close()

        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton(
                f'✅ অ্যাপ্রুভ (+{reward}৳)', callback_data=f'tsk_ok_{sub_id}'
            ),
            InlineKeyboardButton(
                '❌ বাতিল করুন', callback_data=f'tsk_no_{sub_id}'
            ),
        )
        caption = (
            f'📥 **নতুন টাস্ক জমা পড়েছে! (ID: #{sub_id})**\n\n'
            f"📌 টাস্ক: **{t['title']}**\n"
            f'👤 নাম: {tg_name} (@{tg_username if tg_username else "নেই"})\n'
            f'🆔 টেলিগ্রাম আইডি: `{tg_id}`\n'
            f'🌐 IP: `{ip}`\n'
            f'📱 Device: `{fingerprint[:12]}...`\n'
            f'🔑 ওয়েবসাইট UID: `{site_uid}`\n'
            f'👤 ওয়েবসাইট Username: `{site_username}`\n'
            f'💰 রিওয়ার্ড: **{reward} টাকা**'
        )
        bot.edit_message_caption(
            caption=caption,
            chat_id=ADMIN_ID,
            message_id=sent.message_id,
            parse_mode='Markdown',
            reply_markup=markup,
        )

        return jsonify({
            'ok': True,
            'message': f'টাস্ক #{sub_id} সফলভাবে জমা হয়েছে! অ্যাডমিন যাচাই করবেন।',
        })
    except Exception as e:
        logger.error(f'Mini app task error: {e}')
        return jsonify({'ok': False, 'message': 'সাবমিট করতে সমস্যা হয়েছে।'})


@app.route('/api/withdraw', methods=['POST'])
def api_withdraw():
    try:
        data = request.get_json()
        tg_id = int(data.get('tg_id', 0))
        method = data.get('method', '')
        number = data.get('number', '').strip()
        amount = int(data.get('amount', 0))

        u = get_user(tg_id)
        if not u:
            return jsonify({'ok': False, 'message': 'বটে আগে /start দিন!'})
        if u.get('is_blocked') == 1:
            return jsonify({'ok': False, 'message': 'আপনার অ্যাকাউন্টটি ব্লক করা হয়েছে!'})

        bal = get_total_bal(u)
        min_wd = get_setting('min_withdraw')

        if amount < min_wd:
            return jsonify({
                'ok': False,
                'message': f'সর্বনিম্ন উত্তোলন {min_wd} টাকা।',
            })
        if amount > bal:
            return jsonify({
                'ok': False,
                'message': f'পর্যাপ্ত ব্যালেন্স নেই! আপনার আছে {bal} টাকা।',
            })

        conn = sqlite3.connect('bot_data.db', check_same_thread=False)
        c = conn.cursor()
        c.execute(
            """INSERT INTO withdrawals (user_id, method, number, amount, status, created_at)
               VALUES (?, ?, ?, ?, 'pending', ?)""",
            (
                tg_id,
                method,
                number,
                amount,
                datetime.now().strftime('%Y-%m-%d %H:%M'),
            ),
        )
        wd_id = c.lastrowid
        conn.commit()
        conn.close()

        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton(
                '✅ পেমেন্ট সম্পন্ন', callback_data=f'wdr_ok_{wd_id}'
            ),
            InlineKeyboardButton(
                '❌ বাতিল করুন', callback_data=f'wdr_no_{wd_id}'
            ),
        )
        bot.send_message(
            ADMIN_ID,
            f'💸 **নতুন উত্তোলন রিকোয়েস্ট! (ID: #{wd_id})**\n\n'
            f'🆔 ইউজার আইডি: `{tg_id}`\n'
            f'💰 পরিমাণ: **{amount} টাকা**\n'
            f'🏦 মাধ্যম: **{method}**\n'
            f'📱 নম্বর: `{number}`',
            parse_mode='Markdown',
            reply_markup=markup,
        )
        return jsonify({
            'ok': True,
            'message': f'{amount} টাকা ({method}) উত্তোলনের রিকোয়েস্ট জমা হয়েছে!',
        })
    except Exception as e:
        logger.error(f'Mini app withdraw error: {e}')
        return jsonify({'ok': False, 'message': 'রিকোয়েস্ট পাঠাতে সমস্যা হয়েছে।'})


@app.route('/status')
def status():
    uptime = str(datetime.now() - START_TIME).split('.')[0]
    return jsonify({
        'bot': '@AlaminVaiOfficialBot',
        'status': 'online',
        'uptime': uptime,
    })


def run_web():
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, use_reloader=False)


def keep_alive():
    t = Thread(target=run_web, daemon=True)
    t.start()


# ================= ক্লিন কিবোর্ড মেনু =================
def main_menu_keyboard(user_id=None, lang='bn'):
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    webapp_url = f"{RENDER_URL.rstrip('/')}/webapp"
    if lang == 'en':
        markup.add(
            KeyboardButton('📱 Open Mini App', web_app=WebAppInfo(url=webapp_url))
        )
        markup.add(
            KeyboardButton('🌟 Tasks'),
            KeyboardButton('👤 Profile'),
            KeyboardButton('👥 Refer'),
            KeyboardButton('⚠️ Notice'),
            KeyboardButton('💬 Support'),
            KeyboardButton('🌐 Language'),
        )
        if user_id == ADMIN_ID:
            markup.add(KeyboardButton('🛠 Admin Panel'))
    else:
        markup.add(
            KeyboardButton('📱 মিনি অ্যাপ খুলুন', web_app=WebAppInfo(url=webapp_url))
        )
        markup.add(
            KeyboardButton('🌟 টাস্কসমূহ'),
            KeyboardButton('👤 প্রোফাইল'),
            KeyboardButton('👥 রেফার'),
            KeyboardButton('⚠️ নোটিশ'),
            KeyboardButton('💬 সাপোর্ট'),
            KeyboardButton('🌐 ভাষা'),
        )
        if user_id == ADMIN_ID:
            markup.add(KeyboardButton('🛠 অ্যাডমিন প্যানেল'))
    return markup


def force_sub_markup():
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton('১. ফেসবুক পেজ ফলো করুন', url=FB_LINK),
        InlineKeyboardButton('২. প্রাইভেট প্যানেলে জয়েন করুন', url=PRIVATE_PANEL_LINK),
        InlineKeyboardButton(
            '৩. চ্যানেল ১ (@alaminvai201) জয়েন করুন', url=CHANNELS[0][1]
        ),
        InlineKeyboardButton(
            '৪. চ্যানেল ২ (@Drak_ZX_999) জয়েন করুন', url=CHANNELS[1][1]
        ),
        InlineKeyboardButton(
            '৫. অফিসিয়াল গ্রুপ (@Zaki_Support_Hub) জয়েন করুন', url=CHANNELS[2][1]
        ),
        InlineKeyboardButton(
            '🌐 বিস্তারিত গাইড ও ওয়েবসাইট (Telegra.ph)', url=TELEGRAPH_LINK
        ),
        InlineKeyboardButton(
            '✅ আমি সবগুলো সম্পন্ন করেছি (Verify)', callback_data='verify_join'
        ),
    )
    return markup


# ================= /start ও ভেরিফিকেশন =================
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    args = message.text.split()
    ref_id = None
    if len(args) > 1:
        raw = args[1].replace('ref_', '')
        if raw.isdigit():
            ref_id = int(raw)

    register_user(
        user_id,
        message.from_user.first_name,
        message.from_user.username,
        ref_id,
    )
    lang = get_lang(user_id)

    if is_subscribed(user_id) or user_id == ADMIN_ID:
        text = (
            f'স্বাগতম {message.from_user.first_name}!\n'
            'কাজ করতে, টাস্ক জমা দিতে এবং বিকাশ/নগদ/রকেটে উত্তোলন করতে নিচের **📱 মিনি অ্যাপ খুলুন** অথবা **🌟 টাস্কসমূহ** বাটনে ক্লিক করুন।'
            if lang == 'bn'
            else f'Welcome {message.from_user.first_name}!\n'
            'Tap **📱 Open Mini App** or **🌟 Tasks** below to start working and withdrawing.'
        )
        bot.send_message(
            message.chat.id,
            text,
            parse_mode='Markdown',
            reply_markup=main_menu_keyboard(user_id, lang),
        )
    else:
        bot.send_message(
            message.chat.id,
            'বটটি ব্যবহার করার জন্য অনুগ্রহ করে নিচের সবগুলো ধাপ সম্পন্ন করে **Verify** বাটনে ক্লিক করুন:',
            parse_mode='Markdown',
            reply_markup=force_sub_markup(),
        )


@bot.callback_query_handler(func=lambda call: call.data == 'verify_join')
def verify_callback(call):
    if is_subscribed(call.from_user.id) or call.from_user.id == ADMIN_ID:
        bot.answer_callback_query(
            call.id, 'ভেরিফিকেশন সফল হয়েছে!', show_alert=True
        )
        lang = get_lang(call.from_user.id)
        bot.send_message(
            call.message.chat.id,
            'অভিনন্দন! আপনার ভেরিফিকেশন সম্পন্ন হয়েছে। নিচের মেনু ব্যবহার করুন।',
            reply_markup=main_menu_keyboard(call.from_user.id, lang),
        )
    else:
        bot.answer_callback_query(
            call.id,
            'আপনি এখনো আমাদের সবগুলো চ্যানেল ও গ্রুপে জয়েন করেননি!',
            show_alert=True,
        )


# ================= টাস্কসমূহ বাটন =================
@bot.message_handler(commands=['task', 'tasks'])
@bot.message_handler(func=lambda m: m.text in ['🌟 টাস্কসমূহ', '🌟 Tasks'])
def tasks_handler(message):
    webapp_url = f"{RENDER_URL.rstrip('/')}/webapp"
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton('🌐 ১. 7AS Official Platform (100৳)', url=REG_LINK),
        InlineKeyboardButton('🌐 ২. Prime BD — কোড: PBMDJ9T (100৳)', url=PRIMEBD_LINK),
        InlineKeyboardButton('📄 বিস্তারিত কাজের নিয়ম (Telegra.ph)', url=TELEGRAPH_LINK),
        InlineKeyboardButton(
            '📱 কাজ শেষে মিনি অ্যাপে জমা দিন', web_app=WebAppInfo(url=webapp_url)
        ),
    )
    bot.send_message(
        message.chat.id,
        '🌟 **আজকের কাজসমূহ:**\n\n'
        '১. নিচের যেকোনো লিংকে ক্লিক করে রেজিস্ট্রেশন ও ডিপোজিট সম্পন্ন করুন।\n'
        '২. কাজের বিস্তারিত নিয়ম জানতে **Telegra.ph** বাটনে ক্লিক করুন।\n'
        '৩. কাজ শেষ হলে **«📱 কাজ শেষে মিনি অ্যাপে জমা দিন»** বাটনে ক্লিক করে স্ক্রিনশট ও UID/Username জমা দিন।',
        parse_mode='Markdown',
        reply_markup=markup,
    )


# ================= প্রোফাইল, ব্যালেন্স ও রেফার =================
@bot.message_handler(commands=['profile', 'balance', 'bal'])
@bot.message_handler(
    func=lambda m: m.text
    in ['👤 প্রোফাইল', '👤 Profile', '💰 ব্যালেন্স', '💰 Balance']
)
def profile_handler(message):
    try:
        user_id = message.from_user.id
        u = get_user(user_id)
        if not u:
            register_user(
                user_id,
                message.from_user.first_name or 'User',
                message.from_user.username or '',
            )
            u = get_user(user_id)

        earning = int(u.get('earning_bal') or 0)
        refer = int(u.get('refer_bal') or 0)
        withdrawn = int(u.get('withdrawn_bal') or 0)
        refers = int(u.get('refers') or 0)
        total = earning + refer
        lang = u.get('lang', 'bn')

        safe_name = str(
            u.get('name') or message.from_user.first_name or 'User'
        ).replace('<', '').replace('>', '')
        raw_un = u.get('username') or message.from_user.username or ''
        tg_user = f'@{raw_un}' if raw_un else 'নেই (N/A)'
        status_str = '⛔ ব্লকড' if u.get('is_blocked') == 1 else '✅ সক্রিয়'

        if lang == 'en':
            text = (
                f'👤 <b>My Profile &amp; Wallet</b>\n'
                f'━━━━━━━━━━━━━━━━━━\n'
                f'▪️ <b>Name:</b> {safe_name}\n'
                f'▪️ <b>Username:</b> {tg_user}\n'
                f'▪️ <b>User ID:</b> <code>{user_id}</code>\n'
                f'▪️ <b>Status:</b> {"⛔ Blocked" if u.get("is_blocked") == 1 else "✅ Active"}\n'
                f'━━━━━━━━━━━━━━━━━━\n'
                f'💰 <b>Total Balance:</b> {total} BDT\n'
                f'💵 <b>Earning Balance:</b> {earning} BDT\n'
                f'👥 <b>Refer Balance:</b> {refer} BDT ({refers} refers)\n'
                f'🏦 <b>Total Withdrawn:</b> {withdrawn} BDT'
            )
        else:
            text = (
                f'👤 <b>আমার প্রোফাইল ও ওয়ালেট</b>\n'
                f'━━━━━━━━━━━━━━━━━━\n'
                f'▪️ <b>নাম:</b> {safe_name}\n'
                f'▪️ <b>ইউজারনেম:</b> {tg_user}\n'
                f'▪️ <b>ইউজার আইডি:</b> <code>{user_id}</code>\n'
                f'▪️ <b>অবস্থা:</b> {status_str}\n'
                f'━━━━━━━━━━━━━━━━━━\n'
                f'💰 <b>মোট ব্যালেন্স:</b> {total} টাকা\n'
                f'💵 <b>আর্নিং ব্যালেন্স:</b> {earning} টাকা\n'
                f'👥 <b>রেফার ব্যালেন্স:</b> {refer} টাকা (মোট রেফার: {refers} জন)\n'
                f'🏦 <b>মোট উত্তোলন:</b> {withdrawn} টাকা'
            )

        bot.send_message(message.chat.id, text, parse_mode='HTML')
    except Exception as e:
        logger.error(f'Profile handler error: {e}')
        bot.send_message(
            message.chat.id,
            '⚠️ প্রোফাইল লোড করতে সমস্যা হয়েছে। অনুগ্রহ করে বটে আবার /start দিন।',
        )


@bot.message_handler(func=lambda m: m.text in ['👥 রেফার', '👥 Refer'])
def refer_handler(message):
    user_id = message.from_user.id
    u = get_user(user_id)
    if not u:
        register_user(
            user_id, message.from_user.first_name, message.from_user.username
        )
        u = get_user(user_id)
    lang = u.get('lang', 'bn')
    bonus = get_setting('refer_bonus')
    bot_info = bot.get_me()
    ref_link = f'https://t.me/{bot_info.username}?start=ref_{user_id}'
    share_url = f'https://t.me/share/url?url={urllib.parse.quote(ref_link)}'

    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(
            '🔗 লিংক শেয়ার করুন' if lang == 'bn' else '🔗 Share Link',
            url=share_url,
        )
    )
    text = (
        f'👥 **রেফার**\n\nবোনাস: **{bonus} টাকা**\nকমিশন: **{REFER_COMMISSION}%**\n'
        f"মোট রেফার: **{u['refers']} জন**\nমোট আয়: **{u['refer_bal']} টাকা**\n\n"
        f'`{ref_link}`'
    )
    bot.send_message(
        message.chat.id, text, parse_mode='Markdown', reply_markup=markup
    )


# ================= নোটিশ ও সাপোর্ট =================
@bot.message_handler(commands=['notice'])
@bot.message_handler(func=lambda m: m.text in ['⚠️ নোটিশ', '⚠️ Notice'])
def notice_handler(message):
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(
            '🌐 অফিসিয়াল ওয়েবসাইট ও গাইড (Telegra.ph)', url=TELEGRAPH_LINK
        )
    )
    notice_text = (
        '⚠️ **গুরুত্বপূর্ণ নোটিশ (Notice):**\n\n'
        '১. **একই ডিভাইস থেকে দুইটি অ্যাকাউন্ট তৈরি করা যাবে না।** (এমনটি করলে অ্যাকাউন্ট স্বয়ংক্রিয়ভাবে ব্লক হবে)\n'
        '২. পরবর্তী নতুন নতুন আপডেট এবং কাজ এখানেই দেওয়া হবে।\n'
        '৩. যেকোনো প্রয়োজনে বা সমস্যার জন্য সাপোর্টে ক্লিক করে সরাসরি **অ্যাডমিনের সাথে যোগাযোগ করুন**।'
    )
    bot.send_message(
        message.chat.id,
        notice_text,
        parse_mode='Markdown',
        reply_markup=markup,
    )


@bot.message_handler(commands=['help', 'contact'])
@bot.message_handler(func=lambda m: m.text in ['💬 সাপোর্ট', '💬 Support'])
def support_handler(message):
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton(
            '👨‍💼 অ্যাডমিনের সাথে যোগাযোগ করুন',
            url=f'https://t.me/{ADMIN_USERNAME}',
        ),
        InlineKeyboardButton(
            '🌐 অফিসিয়াল ফেসবুক পেজ',
            url=FB_LINK,
        ),
    )
    support_text = (
        '💬 **সাপোর্ট ও সহায়তা**\n\n'
        'নতুন নতুন আপডেট এবং কাজ সম্পর্কে জানতে নিচের বাটনে ক্লিক করে সরাসরি **অ্যাডমিনের সাথে যোগাযোগ করুন**।'
    )
    bot.send_message(
        message.chat.id,
        support_text,
        parse_mode='Markdown',
        reply_markup=markup,
    )


@bot.message_handler(func=lambda m: m.text in ['🌐 ভাষা', '🌐 Language'])
def lang_handler(message):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton('🇧🇩 বাংলা', callback_data='setlang_bn'),
        InlineKeyboardButton('🇺🇸 English', callback_data='setlang_en'),
    )
    bot.send_message(
        message.chat.id,
        '🌐 **ভাষা / Language**',
        parse_mode='Markdown',
        reply_markup=markup,
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith('setlang_'))
def setlang_cb(call):
    new_lang = call.data.replace('setlang_', '')
    set_lang(call.from_user.id, new_lang)
    bot.answer_callback_query(call.id, 'Updated ✅')
    msg_text = (
        '✅ ভাষা **বাংলা** সেট করা হয়েছে।'
        if new_lang == 'bn'
        else '✅ Language updated to **English**.'
    )
    bot.send_message(
        call.message.chat.id,
        msg_text,
        parse_mode='Markdown',
        reply_markup=main_menu_keyboard(call.from_user.id, new_lang),
    )


# ================= উন্নত অ্যাডমিন প্যানেল =================
@bot.message_handler(commands=['admin'])
@bot.message_handler(
    func=lambda m: m.text in ['🛠 অ্যাডমিন প্যানেল', '🛠 Admin Panel']
)
def admin_panel(message):
    if message.from_user.id != ADMIN_ID:
        return
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton(
            '🛡 IP ও Device সিকিউরিটি (Block/Unblock)',
            callback_data='adm_ip_logs',
        ),
        InlineKeyboardButton(
            '📱 Device Details ও Visit Count',
            callback_data='adm_device_details',
        ),
        InlineKeyboardButton(
            '📥 পেন্ডিং টাস্কসমূহ (অ্যাপ্রুভ/বাতিল)',
            callback_data='adm_pending_tasks',
        ),
        InlineKeyboardButton(
            '💸 পেন্ডিং উত্তোলনসমূহ', callback_data='adm_pending_wds'
        ),
        InlineKeyboardButton('📊 মোট ইউজার ও পরিসংখ্যান', callback_data='adm_stats'),
        InlineKeyboardButton(
            '📢 সবাইকে মেসেজ পাঠান (Broadcast)', callback_data='adm_broadcast'
        ),
        InlineKeyboardButton(
            '⚙️ সেটিংস ও ব্যালেন্স এডিট কমান্ড', callback_data='adm_settings'
        ),
        InlineKeyboardButton(
            '🔐 প্রাইভেট প্যানেল লিংক', url=PRIVATE_PANEL_LINK
        ),
        InlineKeyboardButton(
            '🛡 ২৪/৭ সিকিউরিটি ও আপটাইম', callback_data='adm_security'
        ),
    )
    bot.send_message(
        message.chat.id,
        '🛠 **অ্যাডমিন কন্ট্রোল প্যানেল**\nসব টাস্ক, উত্তোলন, IP ও ভিজিট কাউন্ট এখান থেকে নিয়ন্ত্রণ করুন:',
        parse_mode='Markdown',
        reply_markup=markup,
    )


@bot.callback_query_handler(func=lambda call: call.data == 'adm_ip_logs')
def adm_ip_logs(call):
    if call.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute(
        "SELECT user_id, name, ip_address, device_id, country, is_blocked FROM users WHERE ip_address != '' ORDER BY is_blocked DESC, user_id DESC LIMIT 15"
    )
    rows = c.fetchall()
    conn.close()

    if not rows:
        bot.answer_callback_query(
            call.id, 'এখনো কোনো IP ডাটা রেকর্ড হয়নি।', show_alert=True
        )
        return

    bot.answer_callback_query(call.id)
    text = '🛡 **সর্বশেষ ১৫ জন ইউজারের IP ও Device রিপোর্ট:**\n\n'
    for r in rows:
        st = '⛔ BLOCKED' if r['is_blocked'] == 1 else '✅ ACTIVE'
        dev = (r['device_id'] or '')[:10]
        text += (
            f"• **{r['name']}** (`{r['user_id']}`) — {st}\n"
            f"  IP: `{r['ip_address']}` ({r['country']})\n"
            f'  Device: `{dev}`\n\n'
        )
    text += 'ব্লক করতে: `/block USER_ID`\nআনব্লক করতে: `/unblock USER_ID`'
    bot.send_message(ADMIN_ID, text, parse_mode='Markdown')


@bot.callback_query_handler(func=lambda call: call.data == 'adm_device_details')
def adm_device_details(call):
    if call.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT COUNT(*) as total FROM link_visits')
    total_visits = c.fetchone()['total']
    c.execute('SELECT * FROM link_visits ORDER BY id DESC LIMIT 10')
    rows = c.fetchall()
    conn.close()

    if not rows:
        bot.answer_callback_query(
            call.id, 'এখনো কোনো ভিজিট রেকর্ড হয়নি।', show_alert=True
        )
        return

    bot.answer_callback_query(call.id)
    header = (
        f'📊 **মোট লিংক ভিজিট সংখ্যা: {total_visits} বার**\n'
        f'সর্বশেষ ১০টি ভিজিটের Device Details নিচে দেওয়া হলো:'
    )
    bot.send_message(ADMIN_ID, header, parse_mode='Markdown')

    for r in rows:
        loc = f"{r['city'] or 'N/A'} / {r['country'] or 'N/A'}"
        text = (
            f"👁 **ভিজিট #{r['id']}**\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"👤 **User:** {r['tg_name']} (`{r['tg_id']}`)\n"
            f"🌐 **IP:** `{r['ip_address']}`\n"
            f"📍 **Location:** {loc}\n"
            f"📡 **ISP:** {r['isp'] or 'N/A'}\n"
            f"📱 **Device Name:** {r['device_name'] or 'N/A'}\n"
            f"💻 **OS / Browser:** {r['os_name'] or 'N/A'} / {r['browser_name'] or 'N/A'}\n"
            f"🔑 **Device ID:** `{(r['device_id'] or '')[:16]}`\n"
            f"🔗 **Source:** {r['ref_source'] or 'Mini App'}\n"
            f"🕒 **Time:** {r['visited_at']}"
        )
        bot.send_message(ADMIN_ID, text, parse_mode='Markdown')


@bot.callback_query_handler(func=lambda call: call.data == 'adm_pending_tasks')
def adm_pending_tasks(call):
    if call.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute(
        "SELECT * FROM task_submissions WHERE status='pending' ORDER BY id ASC LIMIT 10"
    )
    rows = c.fetchall()
    conn.close()

    if not rows:
        bot.answer_callback_query(
            call.id, 'কোনো পেন্ডিং টাস্ক নেই! ✅', show_alert=True
        )
        return

    bot.answer_callback_query(call.id)
    for r in rows:
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton(
                f"✅ অ্যাপ্রুভ (+{r['reward']}৳)",
                callback_data=f"tsk_ok_{r['id']}",
            ),
            InlineKeyboardButton(
                '❌ বাতিল করুন', callback_data=f"tsk_no_{r['id']}"
            ),
        )
        caption = (
            f"📥 **পেন্ডিং টাস্ক #{r['id']}**\n\n"
            f"📌 টাস্ক: **{r['task_title']}**\n"
            f"👤 নাম: {r['tg_name']} (@{r['tg_username'] or 'নেই'})\n"
            f"🆔 টেলিগ্রাম আইডি: `{r['user_id']}`\n"
            f"🔑 ওয়েবসাইট UID: `{r['site_uid']}`\n"
            f"👤 ওয়েবসাইট Username: `{r['site_username']}`\n"
            f"💰 রিওয়ার্ড: **{r['reward']} টাকা**\n"
            f"🕒 সময়: {r['created_at']}"
        )
        try:
            bot.send_photo(
                ADMIN_ID,
                r['photo_file_id'],
                caption=caption,
                parse_mode='Markdown',
                reply_markup=markup,
            )
        except Exception:
            bot.send_message(
                ADMIN_ID, caption, parse_mode='Markdown', reply_markup=markup
            )


@bot.callback_query_handler(func=lambda call: call.data.startswith('tsk_ok_'))
def tsk_approve_cb(call):
    if call.from_user.id != ADMIN_ID:
        return
    sub_id = int(call.data.replace('tsk_ok_', ''))
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM task_submissions WHERE id=?', (sub_id,))
    r = c.fetchone()
    if not r or r['status'] != 'pending':
        conn.close()
        bot.answer_callback_query(
            call.id, 'এটি আগেই প্রসেস করা হয়েছে।', show_alert=True
        )
        return

    c.execute("UPDATE task_submissions SET status='approved' WHERE id=?", (sub_id,))
    c.execute(
        'UPDATE users SET earning_bal = earning_bal + ? WHERE user_id=?',
        (r['reward'], r['user_id']),
    )
    conn.commit()
    conn.close()

    bot.answer_callback_query(call.id, '✅ টাস্ক অ্যাপ্রুভ হয়েছে!', show_alert=True)
    bot.edit_message_caption(
        caption=f"✅ **অ্যাপ্রুভ করা হয়েছে (টাস্ক #{sub_id})** — ইউজার `{r['user_id']}` কে {r['reward']} টাকা দেওয়া হয়েছে।",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode='Markdown',
    )
    try:
        bot.send_message(
            r['user_id'],
            f"🎉 **অভিনন্দন!** আপনার টাস্ক (**{r['task_title']}**) অ্যাপ্রুভ হয়েছে এবং আপনার অ্যাকাউন্টে **{r['reward']} টাকা** যোগ করা হয়েছে!",
            parse_mode='Markdown',
        )
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data.startswith('tsk_no_'))
def tsk_cancel_cb(call):
    if call.from_user.id != ADMIN_ID:
        return
    sub_id = int(call.data.replace('tsk_no_', ''))
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM task_submissions WHERE id=?', (sub_id,))
    r = c.fetchone()
    if not r or r['status'] != 'pending':
        conn.close()
        bot.answer_callback_query(
            call.id, 'এটি আগেই প্রসেস করা হয়েছে।', show_alert=True
        )
        return

    c.execute("UPDATE task_submissions SET status='rejected' WHERE id=?", (sub_id,))
    conn.commit()
    conn.close()

    bot.answer_callback_query(call.id, '❌ টাস্ক বাতিল করা হয়েছে!', show_alert=True)
    bot.edit_message_caption(
        caption=f"❌ **বাতিল করা হয়েছে (টাস্ক #{sub_id})** — ইউজার `{r['user_id']}`।",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode='Markdown',
    )
    try:
        bot.send_message(
            r['user_id'],
            f"❌ দুঃখিত! আপনার জমা দেওয়া টাস্ক (**{r['task_title']}**) সঠিক প্রমাণ না থাকায় বাতিল করা হয়েছে।",
            parse_mode='Markdown',
        )
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data == 'adm_pending_wds')
def adm_pending_wds(call):
    if call.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute(
        "SELECT * FROM withdrawals WHERE status='pending' ORDER BY id ASC LIMIT 10"
    )
    rows = c.fetchall()
    conn.close()

    if not rows:
        bot.answer_callback_query(
            call.id, 'কোনো পেন্ডিং উত্তোলন নেই! ✅', show_alert=True
        )
        return

    bot.answer_callback_query(call.id)
    for r in rows:
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton(
                '✅ পেমেন্ট সম্পন্ন', callback_data=f"wdr_ok_{r['id']}"
            ),
            InlineKeyboardButton(
                '❌ বাতিল করুন', callback_data=f"wdr_no_{r['id']}"
            ),
        )
        bot.send_message(
            ADMIN_ID,
            f"💸 **পেন্ডিং উত্তোলন #{r['id']}**\n🆔 ইউজার: `{r['user_id']}`\n"
            f"💰 পরিমাণ: **{r['amount']} টাকা**\n🏦 মাধ্যম: **{r['method']}**\n"
            f"📱 নম্বর: `{r['number']}`\n🕒 সময়: {r['created_at']}",
            parse_mode='Markdown',
            reply_markup=markup,
        )


@bot.callback_query_handler(func=lambda call: call.data.startswith('wdr_ok_'))
def wdr_ok_cb(call):
    if call.from_user.id != ADMIN_ID:
        return
    wd_id = int(call.data.replace('wdr_ok_', ''))
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM withdrawals WHERE id=?', (wd_id,))
    r = c.fetchone()
    if not r or r['status'] != 'pending':
        conn.close()
        bot.answer_callback_query(call.id, 'আগেই প্রসেস হয়েছে।', show_alert=True)
        return
    c.execute("UPDATE withdrawals SET status='paid' WHERE id=?", (wd_id,))
    c.execute(
        'UPDATE users SET withdrawn_bal = withdrawn_bal + ?, earning_bal = MAX(0, earning_bal - ?) WHERE user_id=?',
        (r['amount'], r['amount'], r['user_id']),
    )
    conn.commit()
    conn.close()
    bot.answer_callback_query(call.id, '✅ পেমেন্ট সম্পন্ন!', show_alert=True)
    bot.edit_message_text(
        text=f"✅ **পেমেন্ট সম্পন্ন হয়েছে (উত্তোলন #{wd_id})** — {r['amount']} টাকা ({r['method']})",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode='Markdown',
    )
    try:
        bot.send_message(
            r['user_id'],
            f"✅ আপনার **{r['amount']} টাকা** ({r['method']}: `{r['number']}`) সফলভাবে পেমেন্ট করা হয়েছে!",
            parse_mode='Markdown',
        )
    except Exception:
        pass


@bot.callback_query_handler(func=lambda call: call.data.startswith('wdr_no_'))
def wdr_no_cb(call):
    if call.from_user.id != ADMIN_ID:
        return
    wd_id = int(call.data.replace('wdr_no_', ''))
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute("UPDATE withdrawals SET status='rejected' WHERE id=?", (wd_id,))
    conn.commit()
    conn.close()
    bot.answer_callback_query(call.id, '❌ বাতিল করা হয়েছে!', show_alert=True)
    bot.edit_message_text(
        text=f'❌ **বাতিল করা হয়েছে (উত্তোলন #{wd_id})**',
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode='Markdown',
    )


@bot.callback_query_handler(func=lambda call: call.data == 'adm_stats')
def adm_stats(call):
    if call.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM users')
    total_users = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM users WHERE is_blocked=1')
    blocked_users = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM link_visits')
    total_visits = c.fetchone()[0]
    c.execute('SELECT SUM(earning_bal + refer_bal) FROM users')
    total_bal = c.fetchone()[0] or 0
    c.execute("SELECT COUNT(*) FROM task_submissions WHERE status='pending'")
    pt = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM withdrawals WHERE status='pending'")
    pw = c.fetchone()[0]
    conn.close()
    bot.send_message(
        call.message.chat.id,
        f'📊 **বটের পরিসংখ্যান**\n\n'
        f'মোট ইউজার: **{total_users} জন**\n'
        f'মোট লিংক ভিজিট: **{total_visits} বার**\n'
        f'ব্লকড ইউজার: **{blocked_users} জন**\n'
        f'মোট ব্যালেন্স: **{total_bal} টাকা**\n'
        f'পেন্ডিং টাস্ক: **{pt} টি**\n'
        f'পেন্ডিং উত্তোলন: **{pw} টি**',
        parse_mode='Markdown',
    )


@bot.callback_query_handler(func=lambda call: call.data == 'adm_security')
def adm_security(call):
    if call.from_user.id != ADMIN_ID:
        return
    uptime = str(datetime.now() - START_TIME).split('.')[0]
    bot.send_message(
        call.message.chat.id,
        f'🛡 **২৪/৭ সিকিউরিটি স্ট্যাটাস**\n\n• স্ট্যাটাস: **অনলাইন ✅**\n• আপটাইম: `{uptime}`\n• অ্যান্টি-ফ্রড (IP + Device + Visit Counter + VPN): **সক্রিয় ✅**',
        parse_mode='Markdown',
    )


@bot.callback_query_handler(func=lambda call: call.data == 'adm_broadcast')
def adm_broadcast(call):
    if call.from_user.id != ADMIN_ID:
        return
    msg = bot.send_message(
        call.message.chat.id, '📢 সব ইউজারকে পাঠানোর মেসেজটি লিখুন:'
    )
    bot.register_next_step_handler(msg, execute_broadcast)


def execute_broadcast(message):
    if message.from_user.id != ADMIN_ID:
        return
    conn = sqlite3.connect('bot_data.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('SELECT user_id FROM users')
    users = c.fetchall()
    conn.close()
    sent, failed = 0, 0
    for (uid,) in users:
        try:
            bot.copy_message(uid, message.chat.id, message.message_id)
            sent += 1
        except Exception:
            failed += 1
    bot.send_message(
        message.chat.id,
        f'✅ ব্রডকাস্ট সম্পন্ন!\nসফল: **{sent}** | ব্যর্থ: **{failed}**',
        parse_mode='Markdown',
    )


@bot.callback_query_handler(func=lambda call: call.data == 'adm_settings')
def adm_settings(call):
    if call.from_user.id != ADMIN_ID:
        return
    bot.send_message(
        call.message.chat.id,
        '⚙️ **কমান্ডসমূহ:**\n\n'
        '• টাস্ক রিওয়ার্ড: `/settask 100`\n'
        '• রেফার বোনাস: `/setrefer 48`\n'
        '• সর্বনিম্ন উইথড্র: `/setwithdraw 300`\n'
        '• ব্যালেন্স যোগ/বিয়োগ: `/addbal USER_ID 100`\n'
        '• ইউজার ব্লক: `/block USER_ID`\n'
        '• ইউজার আনব্লক: `/unblock USER_ID`',
        parse_mode='Markdown',
    )


@bot.message_handler(commands=['block'])
def cmd_block(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        uid = int(message.text.split()[1])
        conn = sqlite3.connect('bot_data.db', check_same_thread=False)
        c = conn.cursor()
        c.execute(
            "UPDATE users SET is_blocked=1, block_reason='অ্যাডমিন কর্তৃক ব্লক করা হয়েছে।' WHERE user_id=?",
            (uid,),
        )
        conn.commit()
        conn.close()
        bot.reply_to(message, f'⛔ ইউজার `{uid}` কে ব্লক করা হয়েছে।', parse_mode='Markdown')
    except Exception:
        bot.reply_to(message, 'ব্যবহার: `/block USER_ID`', parse_mode='Markdown')


@bot.message_handler(commands=['unblock'])
def cmd_unblock(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        uid = int(message.text.split()[1])
        conn = sqlite3.connect('bot_data.db', check_same_thread=False)
        c = conn.cursor()
        c.execute(
            "UPDATE users SET is_blocked=0, block_reason='' WHERE user_id=?",
            (uid,),
        )
        conn.commit()
        conn.close()
        bot.reply_to(message, f'✅ ইউজার `{uid}` কে আনব্লক করা হয়েছে।', parse_mode='Markdown')
    except Exception:
        bot.reply_to(message, 'ব্যবহার: `/unblock USER_ID`', parse_mode='Markdown')


@bot.message_handler(commands=['settask'])
def cmd_settask(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        val = int(message.text.split()[1])
        set_setting('task_reward', val)
        bot.reply_to(message, f'✅ টাস্ক রিওয়ার্ড: **{val} টাকা**', parse_mode='Markdown')
    except Exception:
        pass


@bot.message_handler(commands=['setrefer'])
def cmd_setrefer(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        val = int(message.text.split()[1])
        set_setting('refer_bonus', val)
        bot.reply_to(message, f'✅ রেফার বোনাস: **{val} টাকা**', parse_mode='Markdown')
    except Exception:
        pass


@bot.message_handler(commands=['setwithdraw'])
def cmd_setwithdraw(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        val = int(message.text.split()[1])
        set_setting('min_withdraw', val)
        bot.reply_to(message, f'✅ সর্বনিম্ন উইথড্র: **{val} টাকা**', parse_mode='Markdown')
    except Exception:
        pass


@bot.message_handler(commands=['addbal'])
def cmd_addbal(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        parts = message.text.split()
        uid, amount = int(parts[1]), int(parts[2])
        conn = sqlite3.connect('bot_data.db', check_same_thread=False)
        c = conn.cursor()
        c.execute(
            'UPDATE users SET earning_bal = earning_bal + ? WHERE user_id=?',
            (amount, uid),
        )
        conn.commit()
        conn.close()
        bot.reply_to(
            message,
            f'✅ ইউজার `{uid}`-এর ব্যালেন্সে **{amount} টাকা** আপডেট হয়েছে।',
            parse_mode='Markdown',
        )
    except Exception:
        pass


# ================= ২৪/৭ অটো-রিকানেক্ট রানার =================
if __name__ == '__main__':
    keep_alive()
    start_watchdog()
    logger.info('Alamin Vai Official Bot + Telegra.ph + PrimeBD Theme চালু হয়েছে...')
    try:
        bot.send_message(
            ADMIN_ID,
            '✅ **Alamin Vai Official Bot** নতুন ফেসবুক লিংক, Telegra.ph গাইড, প্রিমিয়াম থিম, Visit Counter ও অ্যান্টি-ফ্রড সিস্টেমসহ চালু হয়েছে!',
            parse_mode='Markdown',
        )
    except Exception:
        pass

    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=60)
        except Exception as e:
            logger.error(f'Polling error: {e}. Reconnecting in 5s...')
            time.sleep(5)
