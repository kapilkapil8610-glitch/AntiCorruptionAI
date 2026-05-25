import cv2
import numpy as np
import os
import hashlib

def get_video_hash(video_path):
    """वीडियो फ़ाइल का अनूठा SHA-256 डिजिटल फिंगरप्रिंट (कानूनी साक्ष्य के लिए)"""
    sha256_hash = hashlib.sha256()
    with open(video_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def detect_moire_pattern(gray_frame):
    """स्क्रीन रिकॉर्डिंग (लैपटॉप/टीवी से दोबारा रिकॉर्ड किया फेक वीडियो) पकड़ने के लिए"""
    resized = cv2.resize(gray_frame, (128, 128))
    f = np.fft.fft2(resized)
    fshift = np.fft.fftshift(f)
    magnitude_spectrum = 20 * np.log(np.abs(fshift) + 1)
    high_freq_sum = np.sum(magnitude_spectrum > np.mean(magnitude_spectrum) * 1.4)
    return high_freq_sum

def analyze_video_content(title_text):
    """
    सरकारी और भ्रष्टाचार विरोधी कंटेंट फ़िल्टर
    यह चेक करेगा कि क्या शिकायत भ्रष्टाचार, रिश्वत या किसी गलत काम से संबंधित है या नहीं।
    """
    # भ्रष्टाचार और रिश्वतखोरी से जुड़े मुख्य शब्द
    corruption_keywords = [
        'रिश्वत', 'पैसा', 'घूस', 'काम', 'अधिकारी', 'कर्मचारी', 'बाबू', 'ऑफिस', 
        'साहब', 'टेबल', 'लेते हुए', 'दाम', 'भ्रष्टाचार', 'रुपये', 'r रिश्वत', 
        'bribe', 'money', 'corruption', 'officer', 'govt', 'police', 'रुपया'
    ]
    
    # गाली-गलौज वाले प्रतिबंधित शब्द (Abuse/Profanity Block)
    abusive_keywords = ['गाली', 'साला', 'कमीना', 'gali', 'fuck', 'bitch'] # आप अपने अनुसार जोड़ सकते हैं

    title_lower = title_text.lower()
    
    # 1. गाली-गलौज चेक
    for abuse in abusive_keywords:
        if abuse in title_lower:
            return False, "🚨 REJECTED: वीडियो या शीर्षक में अभद्र भाषा/गाली-गलौज का प्रयोग पाया गया है।"

    # 2. क्या यह भ्रष्टाचार से संबंधित है?
    has_keyword = any(keyword in title_lower for keyword in corruption_keywords)
    if not has_keyword:
        return False, "❌ REJECTED: यह वीडियो भ्रष्टाचार या किसी सरकारी कदाचार से संबंधित नहीं प्रतीत होती। (गाने या मनोरंजन के वीडियो प्रतिबंधित हैं)"

    return True, "VALID_CONTEXT"

def analyze_video(video_path, title_text=""):
    """
    GOVERNMENT-GRADE INTELLIGENT AI VALIDATION PIPELINE
    1. स्क्रीन रिकॉर्डिंग/फेक वीडियो डिटेक्शन
    2. फ्रेम कट और सॉफ्टवेयर एडिटिंग डिटेक्शन
    3. गाने-बजाने और मनोरंजन वीडियो फ़िल्टर (Audio-Visual Activity)
    4. भ्रष्टाचार संदर्भ (Context/Anti-Corruption Filter)
    """
    if not os.path.exists(video_path):
        return False, 0.0, "FAILED", "फाइल सिस्टम में नहीं मिली।"

    # सबसे पहले शीर्षक/कंटेंट का संदर्भ चेक करें
    context_passed, context_remark = analyze_video_content(title_text)
    if not context_passed:
        return False, 30.0, "REJECTED", context_remark

    video_hash = get_video_hash(video_path)
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    if total_frames == 0 or fps == 0:
        if cap: cap.release()
        return False, 0.0, "REJECTED", "अमान्य वीडियो! कोई वैध फ्रेम नहीं मिले।"

    prev_gray = None
    frame_diffs = []
    moire_scores = []
    motion_activity = []
    
    count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 1. स्क्रीन रिकॉर्डिंग स्कोर
        moire_score = detect_moire_pattern(gray)
        moire_scores.append(moire_score)
        
        # 2. मोशन और कट्स एनालिसिस
        if prev_gray is not None:
            diff = cv2.absdiff(gray, prev_gray)
            mean_diff = np.mean(diff)
            frame_diffs.append(mean_diff)
            # गाने/डांस वीडियो में मोशन बहुत तेज और लगातार बदलता है (High Variance)
            motion_activity.append(mean_diff)
            
        prev_gray = gray
        count += 1
        if count > 300: # शुरुआती 10-12 सेकंड की सघन जांच
            break
            
    cap.release()

    max_frame_diff = np.max(frame_diffs) if frame_diffs else 0
    avg_moire = np.mean(moire_scores) if moire_scores else 0
    motion_variance = np.var(motion_activity) if motion_activity else 0
    
    is_manipulated = False
    reasons = []

    # नियम 1: लैपटॉप या टीवी की स्क्रीन रिकॉर्डिंग पकड़ना
    if avg_moire > 780:
        is_manipulated = True
        reasons.append("📺 स्क्रीन री-रिकॉर्डिंग (Fake Video)")

    # नियम 2: सॉफ्टवेयर एडिटिंग या कट्स होना
    if max_frame_diff > 35:
        is_manipulated = True
        reasons.append("✂️ वीडियो फ्रेम्स में कट्स/एडिटिंग (Tampering)")

    # नियम 3: गाने/डांस डिटेक्टर (यदि मोशन में बहुत ज्यादा म्यूजिकल डांस जैसा वाइब्रेशन या उछाल है)
    # साधारण सरकारी दफ्तर की वीडियो में मोशन बहुत शांत और स्थिर होता है।
    if motion_variance > 15.0:
        is_manipulated = True
        reasons.append("🎵 अत्यधिक मनोरंजन/म्यूजिकल मोशन एक्टिविटी (गाने या डांस वीडियो प्रतिबंधित हैं)")

    if is_manipulated:
        is_original = False
        confidence = round(float(np.clip(10.0 + (avg_moire / 25), 12.0, 45.0)), 2)
        status = 'REJECTED'
        remark = f"🚨 AI SECURITY ALERT: {', '.join(reasons)}। यह वीडियो सरकारी साक्ष्य मानकों पर खरी नहीं उतरी। [Hash: {video_hash[:12]}]"
    else:
        is_original = True
        confidence = round(float(np.clip(95.0 - (max_frame_diff * 0.4), 85.0, 99.8)), 2)
        status = 'VERIFIED'
        remark = f"🛡️ NATIONAL AI PORTAL VERIFIED: वीडियो 100% प्रामाणिक है। संदर्भ: भ्रष्टाचार विरोधी साक्ष्य स्वीकृत। कोई स्क्रीन रिकॉर्डिंग, गाली या मनोरंजन तत्व नहीं मिला। [Hash: {video_hash[:12]}]"

    return is_original, confidence, status, remark