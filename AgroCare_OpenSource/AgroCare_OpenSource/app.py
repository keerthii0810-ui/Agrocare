import os, sqlite3, uuid
from functools import wraps
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session, flash, g, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from PIL import Image, UnidentifiedImageError

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "agrocare.db"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("AGROCARE_SECRET_KEY", "development-only-change-this-secret"),
    MAX_CONTENT_LENGTH=MAX_IMAGE_BYTES,
    UPLOAD_FOLDER=str(UPLOAD_DIR),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

LANGUAGES = {"en": "English", "kn": "ಕನ್ನಡ", "hi": "हिन्दी"}
TEXT = {
"en": {
"brand":"AgroCare","home":"Home","dashboard":"Dashboard","login":"Login","register":"Register",
"logout":"Logout","language":"Language","tagline":"Practical crop health and safer farming guidance",
"hero":"Healthy crops. Informed farmers. Safer harvests.","hero_sub":"Choose your crop, learn about common diseases, upload a plant photo for a guided review, and explore safer farming practices.",
"get_started":"Get started","learn":"Explore crop diseases","name":"Full name","email":"Email","password":"Password",
"phone":"Mobile number","village":"Village","district":"District","crop":"Primary crop","experience":"Farming experience (optional)",
"create_account":"Create account","no_account":"Don't have an account?","have_account":"Already have an account?",
"welcome":"Welcome","my_crop":"Your primary crop","choose_crop":"Choose a crop","disease":"Disease","choose_disease":"Choose a disease",
"view_details":"View disease awareness","symptoms":"Common symptoms","causes":"Possible causes","prevention":"Prevention and management",
"organic":"Organic and biological options","photo":"Upload affected plant photo","upload":"Upload photo",
"photo_note":"JPG, JPEG, PNG or WEBP; maximum 5 MB. The photo is stored for review; this version does not run an AI diagnosis model.",
"upload_success":"Photo uploaded. This is not a confirmed diagnosis. Compare symptoms and contact a local agricultural officer/KVK for confirmation.",
"soil":"Soil report helper","ph":"Soil pH","nitrogen":"Nitrogen (N)","phosphorus":"Phosphorus (P)","potassium":"Potassium (K)",
"soil_help":"Enter values from a laboratory soil test report. Suggestions are general; follow the lab and local agriculture department advice.",
"soil_result":"Soil report recorded","pesticide":"Safer pesticide use","pesticide_text":"Use a pesticide only when the pest or disease is correctly identified and a locally registered product is recommended. Follow the product label and local agricultural advice.",
"safety":"Safety checklist","safety_items":["Read the complete label and confirm the crop and target pest are listed.","Wear the protective equipment specified on the label.","Do not spray in strong wind or near people, animals, wells or water bodies.","Never mix products unless the label explicitly permits it.","Observe the label's pre-harvest interval and re-entry period.","Store products locked away from children, food and animal feed; dispose of containers as directed."],
"admin":"Admin","admin_users":"Registered farmers","recent_uploads":"Recent photo uploads","role_note":"Account type: self-declared farmer; this does not mean farmer identity has been verified.",
"crop_diseases":"Diseases for this crop","no_diseases":"No disease entries are available for this crop yet.","footer":"Open-source agricultural awareness project. Not a substitute for laboratory diagnosis or local expert advice.",
"invalid_login":"Email or password is incorrect.","email_exists":"An account with this email already exists.","saved":"Your account has been created. Please log in.",
"required":"Please complete all required fields.","admin_only":"Admin access required.","back":"Back","profile":"Farmer profile",
"awareness":"Awareness","organic_warning":"Organic products can also harm people or crops when misused. Identify the problem first and follow a trusted local recommendation.",
"uncertain":"A plant photo alone may not distinguish disease, nutrient deficiency, pest damage or environmental stress. This app does not claim an AI diagnosis."
},
"kn": {
"brand":"ಅಗ್ರೋಕೇರ್","home":"ಮುಖಪುಟ","dashboard":"ಡ್ಯಾಶ್‌ಬೋರ್ಡ್","login":"ಲಾಗಿನ್","register":"ನೋಂದಣಿ","logout":"ಲಾಗ್ ಔಟ್","language":"ಭಾಷೆ",
"tagline":"ಬೆಳೆ ಆರೋಗ್ಯ ಮತ್ತು ಸುರಕ್ಷಿತ ಕೃಷಿಗೆ ಪ್ರಾಯೋಗಿಕ ಮಾರ್ಗದರ್ಶನ","hero":"ಆರೋಗ್ಯಕರ ಬೆಳೆಗಳು. ತಿಳಿದಿರುವ ರೈತರು. ಸುರಕ್ಷಿತ ಕೊಯ್ಲು.",
"hero_sub":"ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ, ಸಾಮಾನ್ಯ ರೋಗಗಳ ಬಗ್ಗೆ ತಿಳಿಯಿರಿ, ಸಸ್ಯದ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಮತ್ತು ಸುರಕ್ಷಿತ ಕೃಷಿ ವಿಧಾನಗಳನ್ನು ಅನ್ವೇಷಿಸಿ.",
"get_started":"ಪ್ರಾರಂಭಿಸಿ","learn":"ಬೆಳೆ ರೋಗಗಳನ್ನು ನೋಡಿ","name":"ಪೂರ್ಣ ಹೆಸರು","email":"ಇಮೇಲ್","password":"ಪಾಸ್‌ವರ್ಡ್","phone":"ಮೊಬೈಲ್ ಸಂಖ್ಯೆ",
"village":"ಗ್ರಾಮ","district":"ಜಿಲ್ಲೆ","crop":"ಮುಖ್ಯ ಬೆಳೆ","experience":"ಕೃಷಿ ಅನುಭವ (ಐಚ್ಛಿಕ)","create_account":"ಖಾತೆ ರಚಿಸಿ",
"no_account":"ಖಾತೆ ಇಲ್ಲವೇ?","have_account":"ಈಗಾಗಲೇ ಖಾತೆ ಇದೆಯೇ?","welcome":"ಸ್ವಾಗತ","my_crop":"ನಿಮ್ಮ ಮುಖ್ಯ ಬೆಳೆ","choose_crop":"ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ",
"disease":"ರೋಗ","choose_disease":"ರೋಗ ಆಯ್ಕೆಮಾಡಿ","view_details":"ರೋಗದ ಮಾಹಿತಿ ನೋಡಿ","symptoms":"ಸಾಮಾನ್ಯ ಲಕ್ಷಣಗಳು","causes":"ಸಂಭವನೀಯ ಕಾರಣಗಳು",
"prevention":"ತಡೆಗಟ್ಟುವಿಕೆ ಮತ್ತು ನಿರ್ವಹಣೆ","organic":"ಸಾವಯವ ಮತ್ತು ಜೈವಿಕ ವಿಧಾನಗಳು","photo":"ಬಾಧಿತ ಸಸ್ಯದ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
"upload":"ಫೋಟೋ ಅಪ್‌ಲೋಡ್","photo_note":"JPG, JPEG, PNG ಅಥವಾ WEBP; ಗರಿಷ್ಠ 5 MB. ಈ ಆವೃತ್ತಿಯಲ್ಲಿ AI ರೋಗ ಪತ್ತೆ ಮಾದರಿ ಇಲ್ಲ.",
"upload_success":"ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಆಗಿದೆ. ಇದು ಖಚಿತ ರೋಗನಿರ್ಣಯವಲ್ಲ. ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿ ಅಥವಾ KVK ಸಂಪರ್ಕಿಸಿ.",
"soil":"ಮಣ್ಣಿನ ವರದಿ ಸಹಾಯಕ","ph":"ಮಣ್ಣಿನ pH","nitrogen":"ಸಾರಜನಕ (N)","phosphorus":"ರಂಜಕ (P)","potassium":"ಪೊಟ್ಯಾಸಿಯಂ (K)",
"soil_help":"ಪ್ರಯೋಗಾಲಯದ ಮಣ್ಣಿನ ಪರೀಕ್ಷೆಯ ಮೌಲ್ಯಗಳನ್ನು ನಮೂದಿಸಿ. ಸಲಹೆಗಳು ಸಾಮಾನ್ಯವಾಗಿವೆ; ಸ್ಥಳೀಯ ಕೃಷಿ ಇಲಾಖೆಯ ಸಲಹೆ ಪಾಲಿಸಿ.",
"soil_result":"ಮಣ್ಣಿನ ವರದಿ ದಾಖಲಿಸಲಾಗಿದೆ","pesticide":"ಸುರಕ್ಷಿತ ಕೀಟನಾಶಕ ಬಳಕೆ","pesticide_text":"ಕೀಟ ಅಥವಾ ರೋಗವನ್ನು ಸರಿಯಾಗಿ ಗುರುತಿಸಿದ ನಂತರ ಮತ್ತು ಸ್ಥಳೀಯವಾಗಿ ಅನುಮೋದಿತ ಉತ್ಪನ್ನವನ್ನು ಶಿಫಾರಸು ಮಾಡಿದಾಗ ಮಾತ್ರ ಬಳಸಿ. ಲೇಬಲ್ ಸೂಚನೆ ಪಾಲಿಸಿ.",
"safety":"ಸುರಕ್ಷತಾ ಪರಿಶೀಲನೆ","admin":"ನಿರ್ವಾಹಕ","admin_users":"ನೋಂದಾಯಿತ ರೈತರು","recent_uploads":"ಇತ್ತೀಚಿನ ಫೋಟೋಗಳು",
"role_note":"ಖಾತೆಯ ಪ್ರಕಾರ: ಸ್ವಯಂ ಘೋಷಿತ ರೈತ; ಗುರುತು ಪರಿಶೀಲಿಸಲಾಗಿದೆ ಎಂದರ್ಥವಲ್ಲ.","crop_diseases":"ಈ ಬೆಳೆಯ ರೋಗಗಳು","no_diseases":"ಈ ಬೆಳೆಗೆ ಇನ್ನೂ ರೋಗ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ.",
"footer":"ಮುಕ್ತ ಮೂಲ ಕೃಷಿ ಜಾಗೃತಿ ಯೋಜನೆ. ಪ್ರಯೋಗಾಲಯದ ರೋಗನಿರ್ಣಯ ಅಥವಾ ಸ್ಥಳೀಯ ತಜ್ಞರ ಸಲಹೆಗೆ ಪರ್ಯಾಯವಲ್ಲ.",
"invalid_login":"ಇಮೇಲ್ ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ತಪ್ಪಾಗಿದೆ.","email_exists":"ಈ ಇಮೇಲ್‌ನಿಂದ ಈಗಾಗಲೇ ಖಾತೆ ಇದೆ.","saved":"ಖಾತೆ ರಚಿಸಲಾಗಿದೆ. ದಯವಿಟ್ಟು ಲಾಗಿನ್ ಮಾಡಿ.",
"required":"ಅಗತ್ಯವಿರುವ ಎಲ್ಲಾ ವಿವರಗಳನ್ನು ಭರ್ತಿ ಮಾಡಿ.","admin_only":"ನಿರ್ವಾಹಕರಿಗೆ ಮಾತ್ರ ಪ್ರವೇಶ.","back":"ಹಿಂದೆ","profile":"ರೈತ ವಿವರ",
"awareness":"ಜಾಗೃತಿ","organic_warning":"ಸಾವಯವ ಉತ್ಪನ್ನಗಳನ್ನೂ ತಪ್ಪಾಗಿ ಬಳಸಿದರೆ ಹಾನಿಯಾಗಬಹುದು. ಮೊದಲು ಸಮಸ್ಯೆ ಗುರುತಿಸಿ.",
"uncertain":"ಫೋಟೋ ಮಾತ್ರದಿಂದ ರೋಗ, ಪೋಷಕಾಂಶ ಕೊರತೆ, ಕೀಟ ಹಾನಿ ಅಥವಾ ಪರಿಸರ ಒತ್ತಡವನ್ನು ಬೇರ್ಪಡಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ."
},
"hi": {
"brand":"एग्रोकেয়ার","home":"होम","dashboard":"डैशबोर्ड","login":"लॉग इन","register":"पंजीकरण","logout":"लॉग आउट","language":"भाषा",
"tagline":"फसल स्वास्थ्य और सुरक्षित खेती के लिए उपयोगी मार्गदर्शन","hero":"स्वस्थ फसलें। जागरूक किसान। सुरक्षित उपज।",
"hero_sub":"फसल चुनें, सामान्य रोगों के बारे में जानें, पौधे की तस्वीर अपलोड करें और सुरक्षित खेती के तरीके देखें।",
"get_started":"शुरू करें","learn":"फसल रोग देखें","name":"पूरा नाम","email":"ईमेल","password":"पासवर्ड","phone":"मोबाइल नंबर",
"village":"गाँव","district":"ज़िला","crop":"मुख्य फसल","experience":"खेती का अनुभव (वैकल्पिक)","create_account":"खाता बनाएँ",
"no_account":"खाता नहीं है?","have_account":"पहले से खाता है?","welcome":"स्वागत है","my_crop":"आपकी मुख्य फसल","choose_crop":"फसल चुनें",
"disease":"रोग","choose_disease":"रोग चुनें","view_details":"रोग की जानकारी देखें","symptoms":"सामान्य लक्षण","causes":"संभावित कारण",
"prevention":"रोकथाम और प्रबंधन","organic":"जैविक और जैविक-नियंत्रण विकल्प","photo":"प्रभावित पौधे की तस्वीर अपलोड करें",
"upload":"तस्वीर अपलोड करें","photo_note":"JPG, JPEG, PNG या WEBP; अधिकतम 5 MB। इस संस्करण में AI रोग पहचान मॉडल शामिल नहीं है।",
"upload_success":"तस्वीर अपलोड हुई। यह पुष्ट निदान नहीं है। स्थानीय कृषि अधिकारी या KVK से पुष्टि करें।",
"soil":"मिट्टी रिपोर्ट सहायक","ph":"मिट्टी का pH","nitrogen":"नाइट्रोजन (N)","phosphorus":"फॉस्फोरस (P)","potassium":"पोटैशियम (K)",
"soil_help":"प्रयोगशाला की मिट्टी रिपोर्ट के मान दर्ज करें। सुझाव सामान्य हैं; स्थानीय कृषि विभाग की सलाह मानें।",
"soil_result":"मिट्टी रिपोर्ट दर्ज की गई","pesticide":"सुरक्षित कीटनाशक उपयोग","pesticide_text":"कीट या रोग की सही पहचान और स्थानीय रूप से पंजीकृत उत्पाद की सलाह के बाद ही उपयोग करें। लेबल का पालन करें।",
"safety":"सुरक्षा जाँच","admin":"व्यवस्थापक","admin_users":"पंजीकृत किसान","recent_uploads":"हाल की तस्वीरें",
"role_note":"खाते का प्रकार: स्वयं घोषित किसान; इसका अर्थ पहचान सत्यापित होना नहीं है।","crop_diseases":"इस फसल के रोग","no_diseases":"इस फसल के लिए अभी रोग विवरण उपलब्ध नहीं है।",
"footer":"ओपन-सोर्स कृषि जागरूकता परियोजना। यह प्रयोगशाला निदान या स्थानीय विशेषज्ञ सलाह का विकल्प नहीं है।",
"invalid_login":"ईमेल या पासवर्ड गलत है।","email_exists":"इस ईमेल से खाता पहले से मौजूद है।","saved":"खाता बन गया है। कृपया लॉग इन करें।",
"required":"कृपया सभी आवश्यक जानकारी भरें।","admin_only":"केवल व्यवस्थापक के लिए।","back":"वापस","profile":"किसान प्रोफ़ाइल",
"awareness":"जागरूकता","organic_warning":"जैविक उत्पादों का गलत उपयोग भी लोगों या फसलों को नुकसान पहुँचा सकता है। पहले समस्या पहचानें।",
"uncertain":"केवल तस्वीर से रोग, पोषक तत्वों की कमी, कीट क्षति या मौसम के तनाव में अंतर करना हमेशा संभव नहीं है।"
}
}

# Disease information is curated as awareness examples, not exhaustive diagnosis.
CROPS = {
"rice": {"en":"Rice","kn":"ಅಕ್ಕಿ / ಭತ್ತ","hi":"धान","diseases":[
{"id":"blast","names":{"en":"Rice blast","kn":"ಭತ್ತದ ಬ್ಲಾಸ್ಟ್ ರೋಗ","hi":"धान का ब्लास्ट रोग"},"symptoms":{"en":"Spindle-shaped leaf lesions with grey or whitish centres and darker margins; neck infection may cause empty or poorly filled grains.","kn":"ಎಲೆಗಳಲ್ಲಿ ಮಧ್ಯಭಾಗ ಬೂದು ಅಥವಾ ಬಿಳಿಯಾಗಿರುವ, ಅಂಚು ಗಾಢವಾಗಿರುವ ಉದ್ದವಾದ ಕಲೆಗಳು ಕಾಣಬಹುದು.","hi":"पत्तियों पर बीच में धूसर/सफेद और किनारों पर गहरे रंग के नाव जैसे धब्बे दिख सकते हैं।"},"causes":{"en":"Fungal disease associated with Magnaporthe oryzae; risk is influenced by variety, weather and crop nutrition.","kn":"Magnaporthe oryzae ಎಂಬ ಶಿಲೀಂಧ್ರದಿಂದ ಉಂಟಾಗುವ ರೋಗ; ಹವಾಮಾನ ಮತ್ತು ತಳಿಯ ಪ್ರಭಾವ ಇರುತ್ತದೆ.","hi":"Magnaporthe oryzae नामक कवक से जुड़ा रोग; मौसम और किस्म से जोखिम प्रभावित होता है।"},"manage":{"en":"Use locally recommended resistant varieties, balanced nutrients and field sanitation. Seek local confirmation before treatment.","kn":"ಸ್ಥಳೀಯವಾಗಿ ಶಿಫಾರಸು ಮಾಡಿದ ತಾಳುವ ತಳಿಗಳು, ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ ಮತ್ತು ಹೊಲದ ಸ್ವಚ್ಛತೆ ಪಾಲಿಸಿ.","hi":"स्थानीय रूप से सुझाई गई सहनशील किस्में, संतुलित पोषण और खेत की स्वच्छता अपनाएँ।"},"organic":{"en":"Maintain field hygiene and balanced crop nutrition. Ask the local agriculture office about approved biological options.","kn":"ಹೊಲದ ಸ್ವಚ್ಛತೆ ಮತ್ತು ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ ಕಾಪಾಡಿ. ಅನುಮೋದಿತ ಜೈವಿಕ ವಿಧಾನಗಳಿಗಾಗಿ ಕೃಷಿ ಇಲಾಖೆಯನ್ನು ಸಂಪರ್ಕಿಸಿ.","hi":"खेत की स्वच्छता और संतुलित पोषण रखें। स्वीकृत जैविक विकल्पों के लिए कृषि विभाग से पूछें।"}},
{"id":"blight","names":{"en":"Bacterial leaf blight","kn":"ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಎಲೆ ಅಂಗಮಾರಿ","hi":"जीवाणु पत्ती झुलसा"},"symptoms":{"en":"Water-soaked streaks near leaf tips or margins that may turn yellow and dry; symptoms can spread along the leaf.","kn":"ಎಲೆಯ ತುದಿ ಅಥವಾ ಅಂಚಿನಲ್ಲಿ ನೀರಿನಲ್ಲಿ ನೆನೆದಂತೆ ಗೆರೆಗಳು ಕಾಣಿಸಿಕೊಂಡು ಹಳದಿ ಬಣ್ಣಕ್ಕೆ ತಿರುಗಬಹುದು.","hi":"पत्ती के सिरे या किनारे पर पानी जैसे धब्बे/धारियाँ बनकर पीली और सूखी हो सकती हैं।"},"causes":{"en":"Bacterial disease commonly associated with Xanthomonas oryzae pv. oryzae.","kn":"Xanthomonas oryzae pv. oryzae ಬ್ಯಾಕ್ಟೀರಿಯಾದೊಂದಿಗೆ ಸಂಬಂಧಿಸಿದ ರೋಗ.","hi":"यह Xanthomonas oryzae pv. oryzae जीवाणु से जुड़ा रोग है।"},"manage":{"en":"Use clean planting material, avoid excessive nitrogen and manage water and field residues as locally advised.","kn":"ಆರೋಗ್ಯಕರ ನಾಟಿ ವಸ್ತು ಬಳಸಿ, ಅತಿಯಾದ ಸಾರಜನಕ ತಪ್ಪಿಸಿ ಮತ್ತು ಸ್ಥಳೀಯ ಸಲಹೆಯಂತೆ ನೀರು ನಿರ್ವಹಿಸಿ.","hi":"स्वस्थ रोपण सामग्री लें, अधिक नाइट्रोजन से बचें और स्थानीय सलाह के अनुसार पानी व अवशेष प्रबंधन करें।"},"organic":{"en":"Field sanitation and balanced nutrition support crop health; confirm the cause before applying any product.","kn":"ಹೊಲದ ಸ್ವಚ್ಛತೆ ಮತ್ತು ಸಮತೋಲಿತ ಪೋಷಕಾಂಶ ಬೆಳೆ ಆರೋಗ್ಯಕ್ಕೆ ಸಹಾಯಕ.","hi":"खेत की स्वच्छता और संतुलित पोषण पौधों के स्वास्थ्य में मदद करते हैं।"}}]},
"tomato":{"en":"Tomato","kn":"ಟೊಮೇಟೊ","hi":"टमाटर","diseases":[
{"id":"early_blight","names":{"en":"Early blight","kn":"ಆರಂಭಿಕ ಅಂಗಮಾರಿ","hi":"अगेती झुलसा"},"symptoms":{"en":"Older leaves often develop brown spots with concentric rings; yellowing and leaf drop may follow.","kn":"ಹಳೆಯ ಎಲೆಗಳಲ್ಲಿ ವೃತ್ತಾಕಾರದ ಉಂಗುರಗಳಿರುವ ಕಂದು ಕಲೆಗಳು ಕಾಣಬಹುದು.","hi":"पुरानी पत्तियों पर गोल छल्लों वाले भूरे धब्बे बन सकते हैं।"},"causes":{"en":"Usually associated with the fungus Alternaria solani; wet foliage and crop debris can favour disease.","kn":"ಸಾಮಾನ್ಯವಾಗಿ Alternaria solani ಶಿಲೀಂಧ್ರಕ್ಕೆ ಸಂಬಂಧಿಸಿದೆ.","hi":"आमतौर पर Alternaria solani कवक से जुड़ा होता है।"},"manage":{"en":"Remove badly affected lower leaves, avoid overhead irrigation and rotate crops with non-solanaceous crops where practical.","kn":"ತೀವ್ರವಾಗಿ ಬಾಧಿತ ಕೆಳ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ; ಮೇಲಿನಿಂದ ನೀರು ಸಿಂಪಡಿಸುವುದನ್ನು ತಪ್ಪಿಸಿ.","hi":"बहुत प्रभावित निचली पत्तियाँ हटाएँ और ऊपर से पानी देने से बचें।"},"organic":{"en":"Mulch to reduce soil splash, improve spacing and remove infected plant debris safely.","kn":"ಮಲ್ಚಿಂಗ್, ಸರಿಯಾದ ಅಂತರ ಮತ್ತು ರೋಗಿತ ಅವಶೇಷಗಳ ಸುರಕ್ಷಿತ ವಿಲೇವಾರಿ ಮಾಡಿ.","hi":"मल्चिंग, उचित दूरी और संक्रमित अवशेषों का सुरक्षित निपटान करें।"}},
{"id":"late_blight","names":{"en":"Late blight","kn":"ತಡವಾದ ಅಂಗಮಾರಿ","hi":"पछेती झुलसा"},"symptoms":{"en":"Rapidly enlarging water-soaked dark lesions; white growth may appear on leaf undersides in humid conditions.","kn":"ವೇಗವಾಗಿ ವಿಸ್ತರಿಸುವ ನೀರಿನಂತೆ ಕಾಣುವ ಕಪ್ಪು ಕಲೆಗಳು; ತೇವಾಂಶದಲ್ಲಿ ಎಲೆಯ ಕೆಳಭಾಗದಲ್ಲಿ ಬಿಳಿ ಬೆಳವಣಿಗೆ ಕಾಣಬಹುದು.","hi":"तेजी से बढ़ते गहरे पानी जैसे धब्बे; नमी में पत्ती के नीचे सफेद वृद्धि दिख सकती है।"},"causes":{"en":"Caused by Phytophthora infestans, a fungus-like oomycete favoured by cool, wet conditions.","kn":"Phytophthora infestans ಎಂಬ ಶಿಲೀಂಧ್ರದಂತಿರುವ ಜೀವಿಯಿಂದ ಉಂಟಾಗುತ್ತದೆ.","hi":"Phytophthora infestans नामक जीव से होता है और ठंडे-नम मौसम में बढ़ सकता है।"},"manage":{"en":"Act quickly: isolate affected plants where possible, avoid wet foliage and seek prompt local extension advice.","kn":"ಬಾಧಿತ ಸಸ್ಯಗಳನ್ನು ಸಾಧ್ಯವಾದರೆ ಪ್ರತ್ಯೇಕಿಸಿ; ಎಲೆಗಳು ಹೆಚ್ಚು ಹೊತ್ತು ತೇವವಾಗದಂತೆ ಮಾಡಿ ಮತ್ತು ತಕ್ಷಣ ಸ್ಥಳೀಯ ಸಲಹೆ ಪಡೆಯಿರಿ.","hi":"संभव हो तो प्रभावित पौधों को अलग करें, पत्तियों को लंबे समय तक गीला न रखें और तुरंत स्थानीय सलाह लें।"},"organic":{"en":"Remove infected material carefully and improve airflow; do not rely on home mixtures for a fast-moving outbreak.","kn":"ರೋಗಿತ ವಸ್ತುಗಳನ್ನು ಎಚ್ಚರಿಕೆಯಿಂದ ತೆಗೆದು ಗಾಳಿಯ ಹರಿವು ಸುಧಾರಿಸಿ.","hi":"संक्रमित भाग सावधानी से हटाएँ और हवा का आवागमन बढ़ाएँ।"}}]},
"potato":{"en":"Potato","kn":"ಆಲೂಗಡ್ಡೆ","hi":"आलू","diseases":[
{"id":"late_blight","names":{"en":"Late blight","kn":"ತಡವಾದ ಅಂಗಮಾರಿ","hi":"पछेती झुलसा"},"symptoms":{"en":"Water-soaked dark leaf patches that enlarge quickly; tubers may develop firm brown rot.","kn":"ಎಲೆಗಳಲ್ಲಿ ನೀರಿನಂತೆ ಕಪ್ಪು ಕಲೆಗಳು ವೇಗವಾಗಿ ವಿಸ್ತರಿಸಬಹುದು; ಗೆಡ್ಡೆಗಳಲ್ಲಿ ಕಂದು ಕೊಳೆ ಕಾಣಬಹುದು.","hi":"पत्तियों पर गहरे पानी जैसे धब्बे तेजी से फैलते हैं; कंदों में भूरी सड़न हो सकती है।"},"causes":{"en":"Phytophthora infestans; cool, wet weather favours spread.","kn":"Phytophthora infestans ಜೀವಿ; ತಂಪು ಮತ್ತು ತೇವ ಹವಾಮಾನದಲ್ಲಿ ಹರಡಬಹುದು.","hi":"Phytophthora infestans; ठंडा और नम मौसम फैलाव को बढ़ावा देता है।"},"manage":{"en":"Use healthy certified seed tubers, destroy volunteer plants and seek local advice quickly when symptoms appear.","kn":"ಆರೋಗ್ಯಕರ ಪ್ರಮಾಣಿತ ಬೀಜ ಗೆಡ್ಡೆ ಬಳಸಿ; ಲಕ್ಷಣ ಕಂಡಾಗ ಸ್ಥಳೀಯ ಸಲಹೆ ಪಡೆಯಿರಿ.","hi":"स्वस्थ प्रमाणित बीज कंद लें और लक्षण दिखने पर तुरंत स्थानीय सलाह लें।"},"organic":{"en":"Use crop rotation, clean seed and remove infected residues; confirm the diagnosis before any treatment.","kn":"ಬೆಳೆ ಪರಿವರ್ತನೆ, ಸ್ವಚ್ಛ ಬೀಜ ಮತ್ತು ರೋಗಿತ ಅವಶೇಷಗಳ ತೆರವು ಮಾಡಿ.","hi":"फसल चक्र, साफ बीज और संक्रमित अवशेष हटाने पर ध्यान दें।"}}]},
"cotton":{"en":"Cotton","kn":"ಹತ್ತಿ","hi":"कपास","diseases":[
{"id":"bacterial_blight","names":{"en":"Bacterial blight","kn":"ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಬ್ಲೈಟ್","hi":"जीवाणु झुलसा"},"symptoms":{"en":"Angular water-soaked leaf spots, darkening veins and sometimes black lesions on stems or bolls.","kn":"ಕೋನಾಕಾರದ ನೀರಿನಂತೆ ಕಲೆಗಳು, ಕಪ್ಪಾಗುವ ನರಗಳು ಮತ್ತು ಕೆಲವೊಮ್ಮೆ ಕಾಂಡ/ಬೋಲ್ ಮೇಲೆ ಕಲೆಗಳು.","hi":"कोणीय पानी जैसे धब्बे, नसों का काला पड़ना और कभी-कभी तने या डोडे पर धब्बे।"},"causes":{"en":"Bacterial disease associated with Xanthomonas citri pv. malvacearum.","kn":"Xanthomonas citri pv. malvacearum ಬ್ಯಾಕ್ಟೀರಿಯಾದೊಂದಿಗೆ ಸಂಬಂಧಿಸಿದೆ.","hi":"Xanthomonas citri pv. malvacearum जीवाणु से जुड़ा रोग।"},"manage":{"en":"Use healthy seed and locally recommended tolerant varieties; avoid moving infected plant material between fields.","kn":"ಆರೋಗ್ಯಕರ ಬೀಜ ಮತ್ತು ಸ್ಥಳೀಯವಾಗಿ ಶಿಫಾರಸು ಮಾಡಿದ ತಾಳುವ ತಳಿ ಬಳಸಿ.","hi":"स्वस्थ बीज और स्थानीय रूप से सुझाई गई सहनशील किस्में अपनाएँ।"},"organic":{"en":"Crop residue hygiene and crop rotation help reduce carry-over; seek local advice.","kn":"ಬೆಳೆ ಅವಶೇಷಗಳ ಸ್ವಚ್ಛತೆ ಮತ್ತು ಬೆಳೆ ಪರಿವರ್ತನೆ ಸಹಾಯಕ.","hi":"फसल अवशेषों की स्वच्छता और फसल चक्र मददगार हैं।"}}]},
"chilli":{"en":"Chilli","kn":"ಮೆಣಸಿನಕಾಯಿ","hi":"मिर्च","diseases":[
{"id":"leaf_curl","names":{"en":"Chilli leaf curl (viral complex)","kn":"ಮೆಣಸಿನ ಎಲೆ ಮುರುಟು (ವೈರಸ್ ಸಂಕೀರ್ಣ)","hi":"मिर्च पत्ती मरोड़ (वायरस समूह)"},"symptoms":{"en":"Leaves may curl, become small or puckered; plants can be stunted. Whiteflies may be present.","kn":"ಎಲೆಗಳು ಮುರುಟಬಹುದು, ಚಿಕ್ಕದಾಗಬಹುದು; ಸಸ್ಯದ ಬೆಳವಣಿಗೆ ಕುಂಠಿತವಾಗಬಹುದು.","hi":"पत्तियाँ मुड़ या सिकुड़ सकती हैं और पौधे बौने रह सकते हैं।"},"causes":{"en":"Often associated with begomoviruses transmitted by whiteflies; similar symptoms can have other causes.","kn":"ಬಿಳಿ ನೊಣಗಳಿಂದ ಹರಡುವ ಬೆಗೊಮೊವೈರಸ್‌ಗಳಿಗೆ ಸಂಬಂಧಿಸಿರಬಹುದು.","hi":"अक्सर सफेद मक्खी से फैलने वाले बेगोमोवायरस से जुड़ा होता है; अन्य कारण भी संभव हैं।"},"manage":{"en":"Remove severely affected plants as locally advised, monitor whiteflies and use clean seedlings and reflective/mulch practices where suitable.","kn":"ಸ್ಥಳೀಯ ಸಲಹೆಯಂತೆ ತೀವ್ರ ಬಾಧಿತ ಸಸ್ಯ ತೆಗೆದುಹಾಕಿ; ಬಿಳಿ ನೊಣಗಳ ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ.","hi":"स्थानीय सलाह के अनुसार गंभीर प्रभावित पौधे हटाएँ और सफेद मक्खी की निगरानी करें।"},"organic":{"en":"Use insect-exclusion nets for nurseries where practical, conserve natural enemies and remove virus-source weeds.","kn":"ನರ್ಸರಿಯಲ್ಲಿ ಕೀಟ ತಡೆ ಬಲೆ ಬಳಸಿ; ಸಹಜ ಶತ್ರುಗಳನ್ನು ಉಳಿಸಿ.","hi":"नर्सरी में कीटरोधी जाली और प्राकृतिक शत्रुओं का संरक्षण करें।"}}]}
}

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None: db.close()

def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL, phone TEXT NOT NULL, village TEXT NOT NULL, district TEXT NOT NULL,
      crop TEXT NOT NULL, experience TEXT, role TEXT NOT NULL DEFAULT 'farmer',
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS uploads(
      id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, crop TEXT NOT NULL,
      disease TEXT, filename TEXT NOT NULL, note TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY(user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS soil_reports(
      id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, crop TEXT NOT NULL,
      ph REAL, nitrogen REAL, phosphorus REAL, potassium REAL,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id)
    );
    """)
    admin_email = os.environ.get("ADMIN_EMAIL")
    admin_password = os.environ.get("ADMIN_PASSWORD")
    if admin_email and admin_password:
        found = db.execute("SELECT id FROM users WHERE email=?", (admin_email.lower(),)).fetchone()
        if not found:
            db.execute("""INSERT INTO users(name,email,password_hash,phone,village,district,crop,role)
                VALUES(?,?,?,?,?,?,?,?)""",
                ("AgroCare Admin", admin_email.lower(), generate_password_hash(admin_password),
                 "0000000000", "—", "—", "rice", "admin"))
    db.commit(); db.close()

def lang():
    code = session.get("lang", "en")
    return code if code in LANGUAGES else "en"

@app.context_processor
def inject_globals():
    return {"t": TEXT[lang()], "lang": lang(), "languages": LANGUAGES, "crops": CROPS}

@app.before_request
def load_user():
    g.user = None
    if session.get("user_id"):
        g.user = get_db().execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not g.user:
            flash(TEXT[lang()]["invalid_login"], "error")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not g.user or g.user["role"] != "admin":
            flash(TEXT[lang()]["admin_only"], "error")
            return redirect(url_for("dashboard"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/language/<code>")
def set_language(code):
    if code in LANGUAGES: session["lang"] = code
    return redirect(request.referrer or url_for("index"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        fields = [request.form.get(k,"").strip() for k in ("name","email","password","phone","village","district","crop")]
        name,email,password,phone,village,district,crop = fields
        experience = request.form.get("experience","").strip()
        if not all(fields) or crop not in CROPS or len(password) < 8:
            flash(TEXT[lang()]["required"] + " Password must contain at least 8 characters.", "error")
        else:
            try:
                db=get_db()
                db.execute("""INSERT INTO users(name,email,password_hash,phone,village,district,crop,experience)
                    VALUES(?,?,?,?,?,?,?,?)""",
                    (name,email.lower(),generate_password_hash(password),phone,village,district,crop,experience))
                db.commit()
                flash(TEXT[lang()]["saved"], "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash(TEXT[lang()]["email_exists"], "error")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        user=get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"],password):
            session.clear(); session["user_id"]=user["id"]
            return redirect(url_for("admin" if user["role"]=="admin" else "dashboard"))
        flash(TEXT[lang()]["invalid_login"], "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    uploads=get_db().execute("SELECT * FROM uploads WHERE user_id=? ORDER BY id DESC LIMIT 5",(g.user["id"],)).fetchall()
    return render_template("dashboard.html", uploads=uploads)

@app.route("/diseases")
def diseases():
    crop=request.args.get("crop","rice")
    if crop not in CROPS: crop="rice"
    return render_template("diseases.html", crop_key=crop, crop_data=CROPS[crop])

@app.route("/disease/<crop>/<disease_id>")
def disease_detail(crop,disease_id):
    crop_data=CROPS.get(crop)
    if not crop_data: return redirect(url_for("diseases"))
    disease=next((d for d in crop_data["diseases"] if d["id"]==disease_id),None)
    if not disease: return redirect(url_for("diseases",crop=crop))
    return render_template("disease_detail.html",crop_key=crop,crop_data=crop_data,disease=disease)

@app.route("/upload", methods=["GET","POST"])
@login_required
def upload():
    if request.method=="POST":
        crop=request.form.get("crop","")
        disease=request.form.get("disease","") or None
        note=request.form.get("note","").strip()
        photo=request.files.get("photo")
        if crop not in CROPS or not photo or not photo.filename:
            flash(TEXT[lang()]["required"],"error")
            return redirect(url_for("upload"))
        ext=photo.filename.rsplit(".",1)[-1].lower() if "." in photo.filename else ""
        if ext not in ALLOWED_EXTENSIONS:
            flash("Please choose a JPG, JPEG, PNG or WEBP image.","error")
            return redirect(url_for("upload"))
        try:
            photo.stream.seek(0,os.SEEK_END); size=photo.stream.tell(); photo.stream.seek(0)
            if size > MAX_IMAGE_BYTES: raise ValueError("Image exceeds 5 MB.")
            image=Image.open(photo.stream); image.verify()
            photo.stream.seek(0)
            image=Image.open(photo.stream)
            if image.width > 6000 or image.height > 6000: raise ValueError("Image dimensions are too large.")
        except (UnidentifiedImageError, OSError, ValueError) as e:
            flash(str(e) or "The uploaded file is not a valid image.","error")
            return redirect(url_for("upload"))
        filename=f"{g.user['id']}_{uuid.uuid4().hex}.{ext}"
        photo.stream.seek(0); photo.save(UPLOAD_DIR/secure_filename(filename))
        get_db().execute("INSERT INTO uploads(user_id,crop,disease,filename,note) VALUES(?,?,?,?,?)",
                         (g.user["id"],crop,disease,filename,note))
        get_db().commit()
        flash(TEXT[lang()]["upload_success"],"success")
        return redirect(url_for("dashboard"))
    return render_template("upload.html")

@app.route("/soil", methods=["GET","POST"])
@login_required
def soil():
    result=None
    if request.method=="POST":
        crop=request.form.get("crop","")
        try:
            vals=[float(request.form.get(k) or 0) for k in ("ph","nitrogen","phosphorus","potassium")]
            if crop not in CROPS or not (0 <= vals[0] <= 14) or any(v<0 for v in vals[1:]): raise ValueError()
            get_db().execute("INSERT INTO soil_reports(user_id,crop,ph,nitrogen,phosphorus,potassium) VALUES(?,?,?,?,?,?)",
                             (g.user["id"],crop,*vals))
            get_db().commit()
            result=vals
        except ValueError:
            flash("Enter valid numeric values. pH must be between 0 and 14; nutrients cannot be negative.","error")
    return render_template("soil.html",result=result)

@app.route("/pesticide")
def pesticide():
    return render_template("pesticide.html")

@app.route("/admin")
@login_required
@admin_required
def admin():
    db=get_db()
    users=db.execute("SELECT id,name,email,village,district,crop,created_at FROM users WHERE role='farmer' ORDER BY id DESC").fetchall()
    uploads=db.execute("""SELECT uploads.*,users.name AS farmer_name FROM uploads JOIN users ON users.id=uploads.user_id
                         ORDER BY uploads.id DESC LIMIT 20""").fetchall()
    return render_template("admin.html",users=users,uploads=uploads)

@app.route("/uploads/<filename>")
@login_required
def uploaded_file(filename):
    row=get_db().execute("SELECT user_id FROM uploads WHERE filename=?",(filename,)).fetchone()
    if not row or (row["user_id"] != g.user["id"] and g.user["role"]!="admin"):
        return "Not found",404
    return send_from_directory(UPLOAD_DIR,filename)

@app.errorhandler(413)
def too_large(e):
    flash("Image is too large. Maximum size is 5 MB.","error")
    return redirect(url_for("upload"))

if __name__=="__main__":
    init_db()
    app.run(debug=os.environ.get("FLASK_DEBUG")=="1")
else:
    init_db()
