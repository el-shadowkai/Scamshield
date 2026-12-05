"""Realistic Indian scam examples for quick testing by users and judges."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScamExample:
    """A clickable scam example scenario."""

    key: str
    button_label: str
    text: str


SCAM_EXAMPLES: list[ScamExample] = [
    ScamExample(
        key="digital_arrest",
        button_label="1. Digital Arrest (Fake Police)",
        text=(
            "Call Transcript (WhatsApp Video Call - Unknown Number +91-98204-XXXXX):\n"
            "\"Hello, I am Inspector Rajesh Sharma from Mumbai Cyber Crime Branch, Badge #4419. "
            "Your Aadhaar card has been used to open a Canara Bank account in Mumbai linked to a ₹2.4 crore "
            "money laundering case. The Supreme Court has issued a non-bailable warrant against you.\n"
            "You are now under DIGITAL ARREST. Do NOT disconnect this video call, do NOT leave your room, "
            "and do NOT tell your wife or children because this is a confidential national security inquiry. "
            "To prove your innocence and close the case right now, transfer ₹85,000 to the official RBI "
            "Verification Escrow Account via RTGS/UPI within 20 minutes. It will be refunded after checking.\""
        ),
    ),
    ScamExample(
        key="fake_bank_kyc",
        button_label="2. Fake Bank KYC SMS",
        text=(
            "SMS from VM-SBIALT:\n"
            "Dear SBI Customer, Your YONO Account & NetBanking has been temporarily SUSPENDED today because "
            "your PAN-KYC is expired. Your ₹1,42,500 balance will be frozen tonight at 9:30 PM. "
            "Update your KYC immediately in 5 minutes here: https://sbi-kyc-verify24.in/pan-update\n"
            "Or call SBI Helpline Officer Mr. Verma on 89104-XXXXX immediately."
        ),
    ),
    ScamExample(
        key="courier_scam",
        button_label="3. Courier / Customs Scam",
        text=(
            "Phone Call Transcript:\n"
            "\"Good morning, this is FedEx Express Mumbai International Desk. An international parcel "
            "booked under your name and Aadhaar number going from Mumbai to Taiwan was stopped by Customs "
            "today morning. Inside the parcel we found 5 expired passports, 3 debit cards, and 240 grams of "
            "MDMA illegal drugs.\n"
            "Press 1 to speak directly to the Narcotics Control Bureau (NCB) officer on Skype right now, "
            "otherwise a police team is being sent to arrest you within 2 hours.\""
        ),
    ),
    ScamExample(
        key="job_offer",
        button_label="4. Fake Job / Task Offer",
        text=(
            "WhatsApp Message from +91-70441-XXXXX (HR Priya):\n"
            "\"Hello! Work from home part-time job with Amazon & YouTube Marketing Partner. "
            "Earn ₹2,800 to ₹6,500 daily using just your mobile phone for 30 minutes!\n"
            "Task: Just like 3 YouTube videos and send screenshots. First 3 likes = ₹150 instant UPI bonus!\n"
            "Join our Telegram Receptionist @Priya_TaskDesk_Official now. Later, complete VIP Merchant "
            "Prepaid Tasks (deposit ₹5,000 and get ₹6,800 back in 10 mins). Limited slots today!\""
        ),
    ),
    ScamExample(
        key="cloned_voice",
        button_label="5. Cloned Relative Voice",
        text=(
            "Voice Call Transcript (Unknown Number, caller sounds exactly like your son Rohan crying):\n"
            "\"Papa... Papa please help me! My phone fell and broke in a bike accident near Hebbal flyover. "
            "I'm calling from a passerby's phone. A car got damaged and the traffic police caught me. "
            "My head is bleeding a little and they are taking me to the station unless I pay ₹38,000 for "
            "hospital & car repair right now!\n"
            "Papa please don't call Mummy, she will get a heart attack from tension! Please GPay ₹38,000 "
            "urgently to this ambulance/police UPI ID: help.care882@okaxis and don't tell anyone.\""
        ),
    ),
    ScamExample(
        key="investment_scam",
        button_label="6. Stock / Investment Scam",
        text=(
            "WhatsApp Group Message — 'SEBI Registered Institutional Block Trading VIP #108':\n"
            "\"Congratulations members! Yesterday our FII Block Trade gave +42% profit in 1 day. "
            "Today at 2:15 PM, our Chief Analyst (certified by SEBI & NSE) is unlocking a Guaranteed 300% "
            "Upper-Circuit Pre-IPO Allotment exclusively for VIP members.\n"
            "Minimum capital: ₹25,000. 100% risk-free & money-back guarantee. Do NOT use Zerodha or Groww—download "
            "our private Institutional Trading App APK here: http://trade-vip-india.top/app.apk\""
        ),
    ),
]


LIVE_CALL_QUICK_LINES: list[tuple[str, str]] = [
    (
        "Line 1: Fake Police Claim",
        "He says he is Inspector Sharma from Mumbai Crime Branch and my Aadhaar is in a money laundering case.",
    ),
    (
        "Line 2: Secrecy & Video Pressure",
        "He told me to lock my door, stay on WhatsApp video, and NOT tell my son or daughter.",
    ),
    (
        "Line 3: Money / OTP Demand",
        "Now he is asking me to transfer ₹50,000 to an RBI verification account or share my OTP.",
    ),
]


def get_example_text(key: str) -> str:
    """Return example text by key, or empty string if unknown."""
    for ex in SCAM_EXAMPLES:
        if ex.key == key:
            return ex.text
    return ""
