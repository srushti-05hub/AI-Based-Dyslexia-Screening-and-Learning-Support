"""
Comprehensive multilingual translation system
Supports English, Hindi, Kannada, Telugu, Tamil, Spanish, Marathi, Punjabi
"""

class MultilingualTranslator:
    def __init__(self):
        self.translations = {
            'en': {  # English
                # Navigation
                'home': 'Home',
                'detection': 'Detection',
                'therapy': 'Therapy',
                'games': 'Games',
                'progress': 'Progress',
                'video_reading': 'Video Reading',
                'eye_tracking_demo': 'Eye Tracking Demo',
                
                # User Profile
                'name': 'Name',
                'age': 'Age',
                'language': 'Language',
                'edit_profile': 'Edit Profile',
                'save_profile': 'Save Profile',
                
                # Detection Page
                'eye_detective_game': 'Eye Detective Game',
                'track_eyes_reading': 'Track your eyes while reading!',
                'real_time_tracker': 'Real-Time Eye Tracker',
                'word_detective': 'Word Detective',
                'letter_artist': 'Letter Artist',
                'camera_setup': 'Camera Setup',
                'start_tracking': 'Start Tracking',
                'stop_tracking': 'Stop Tracking',
                'reset_tracking': 'Reset',
                'tracking_stats': 'Tracking Stats',
                'fps': 'FPS',
                'eye_positions': 'Eye Positions',
                'tracker': 'Tracker',
                'confidence': 'Confidence',
                'heatmap': 'Heatmap',
                'no_heatmap_data': 'No heatmap data yet',
                
                # Games
                'word_game': 'Word Game',
                'drawing': 'Drawing',
                'letter_artist': 'Letter Artist',
                'submit_guess': 'Submit Guess',
                'new_word': 'New Word',
                'start_new_game': 'Start New Game',
                'get_hint': 'Get a Hint',
                'hint_used': 'Hint used',
                'correct': 'Correct!',
                'try_again': 'Try Again',
                
                # Video Reading
                'select_video': 'Select Video',
                'upload_video': 'Upload Video',
                'record_video': 'Record Video',
                'current_text': 'Current Text',
                'previous': 'Previous',
                'next': 'Next',
                'page_of': 'Page {current} of {total}',
                'parent_mode': 'Parent Mode',
                'child_mode': 'Child Mode',
                
                # General
                'welcome': 'Welcome',
                'loading': 'Loading...',
                'error': 'Error',
                'success': 'Success',
                'warning': 'Warning',
                'info': 'Information',
                'save': 'Save',
                'cancel': 'Cancel',
                'delete': 'Delete',
                'edit': 'Edit',
                'view': 'View',
                'settings': 'Settings',
                'help': 'Help',
                'about': 'About',
                'contact': 'Contact',
                'logout': 'Logout',
            },
            
            'hi': {  # Hindi
                # Navigation
                'home': 'होम',
                'detection': 'पतिल',
                'therapy': 'चिकित्सा',
                'games': 'खेल',
                'progress': 'प्रगति',
                'video_reading': 'वीडियो रीडिंग',
                'eye_tracking_demo': 'आई ट्रैकिंग डेमो',
                
                # User Profile
                'name': 'नाम',
                'age': 'आयु',
                'language': 'भाषा',
                'edit_profile': 'प्रोफाइल संपादित करें',
                'save_profile': 'प्रोफाइल सहेजें',
                
                # Detection Page
                'eye_detective_game': 'आई डिटेक्टिव गेम',
                'track_eyes_reading': 'पढ़ते समय अपनी आँखों को ट्रैक करें!',
                'real_time_tracker': 'रियल-टाइम आई ट्रैकिंग',
                'word_detective': 'वर्ड डिटेक्टिव',
                'letter_artist': 'अक्षर कलाकार',
                'camera_setup': 'कैमरा सेटअप',
                'start_tracking': 'ट्रैकिंग शुरू करें',
                'stop_tracking': 'ट्रैकिंग रोकें',
                'reset_tracking': 'रीसेट करें',
                'tracking_stats': 'ट्रैकिंग आँकड़े',
                'fps': 'FPS',
                'eye_positions': 'आँखों की स्थिति',
                'tracker': 'ट्रैकर',
                'confidence': 'विश्वास',
                'heatmap': 'हीटमैप',
                'no_heatmap_data': 'अभी हीटमैप डेटा नहीं है',
                
                # Games
                'word_game': 'वर्ड गेम',
                'drawing': 'ड्राइंग',
                'letter_artist': 'अक्षर कलाकार',
                'submit_guess': 'अनुमान भेजें',
                'new_word': 'नया शब्द',
                'start_new_game': 'नया गेम शुरू करें',
                'get_hint': 'संकेत लें',
                'hint_used': 'संकेत उपयोग गई',
                'correct': 'सही!',
                'try_again': 'फिर से कोशिश करें',
                
                # Video Reading
                'select_video': 'वीडियो चुनें',
                'upload_video': 'वीडियो अपलोड करें',
                'record_video': 'वीडियो रिकॉर्ड करें',
                'current_text': 'वर्तमान टेक्स्ट',
                'previous': 'पिछला',
                'next': 'अगला',
                'page_of': 'पृष्ठ {current} / {total}',
                'parent_mode': 'पैरेंट मोड',
                'child_mode': 'चाइल्ड मोड',
                
                # General
                'welcome': 'स्वागत है',
                'loading': 'लोड हो रहा है...',
                'error': 'त्रुटि',
                'success': 'सफलता',
                'warning': 'चेतावनी',
                'info': 'जानकारी',
                'save': 'सहेजें',
                'cancel': 'रद्द करें',
                'delete': 'मिटाएं',
                'edit': 'संपादित करें',
                'view': 'देखें',
                'settings': 'सेटिंग्स',
                'help': 'मदद',
                'about': 'के बारे में',
                'contact': 'संपर्क करें',
                'logout': 'लॉगआउट',
            },
            
            'kn': {  # Kannada
                # Navigation
                'home': 'ಮುಖಪುಟ',
                'detection': 'ಪತ್ತೆದೆ',
                'therapy': 'ಚಿಕಿತ್ಸೆ',
                'games': 'ಆಟಗಳು',
                'progress': 'ಪ್ರಗತಿ',
                'video_reading': 'ವೀಡಿಯೋ ಓದುವ',
                'eye_tracking_demo': 'ಕಣ್ಣೇಸ್ ಟ್ರ್ಯಾಕಿಂಗ್ ಡೆಮೊ',
                
                # User Profile
                'name': 'ಹೆಸರು',
                'age': 'ವಯಸ್ಸು',
                'language': 'ಭಾಷೆ',
                'edit_profile': 'ಪ್ರೊಫೈಲ್ ಸಂಪಾದಿಸಿ',
                'save_profile': 'ಪ್ರೊಫೈಲ್ ಉಳಿಸಿ',
                
                # Detection Page
                'eye_detective_game': 'ಕಣ್ಣೇಸ್ ಡಿಟೆಕ್ಟಿವ್ ಆಟ',
                'track_eyes_reading': 'ಓದುವಿ ಓದರಲಿ ನಿಮ್ಮ ಕಣ್ಣೇಸ್ ಟ್ರ್ಯಾಕಿಂಗ್!',
                'real_time_tracker': 'ರಿಯಲ್-ಟೈಮ್ ಕಣ್ಣೇಸ್ ಟ್ರ್ಯಾಕಿಂಗ್',
                'word_detective': 'ಪದ ಡಿಟೆಕ್ಟಿವ್',
                'letter_artist': 'ಅಕ್ಷರ ಕಲಾಕಾರ',
                'camera_setup': 'ಕ್ಯಾಮರಾ ಸೆಟಪ್',
                'start_tracking': 'ಟ್ರ್ಯಾಕಿಂಗ್ ಪ್ರಾರಂಭಿಸಿ',
                'stop_tracking': 'ಟ್ರ್ಯಾಕಿಂಗ್ ನಿಲ್ಲಿಸಿ',
                'reset_tracking': 'ಪುನಃ ಸೆಟ್ ಮಾಡಿಸಿ',
                'tracking_stats': 'ಟ್ರ್ಯಾಕಿಂಗ್ ಅಂಕಿಗಳು',
                'fps': 'FPS',
                'eye_positions': 'ಕಣ್ಣೇಸ್ ಸ್ಥಾನಗಳು',
                'tracker': 'ಟ್ರ್ಯಾಕರ್',
                'confidence': '�ಿಶ್ವಾಸ',
                'heatmap': 'ಹೀಟ್‌ಮ್ಯಾಪ್',
                'no_heatmap_data': 'ಇನ್ನೂ ಹೀಟ್‌ಮ್ಯಾಪ್ ಡೇಟಾ ಇಲ್ಲ',
                
                # Games
                'word_game': 'ಪದ ಆಟ',
                'drawing': '�ಿತ್ರಣೆ',
                'letter_artist': 'ಅಕ್ಷರ ಕಲಾಕಾರ',
                'submit_guess': '�ಹ್ಕನ್ನ್ನು ಸಲ್ಲಿಸಿ',
                'new_word': 'ಹೊಸ ಪದ',
                'start_new_game': 'ಹೊಸ ಆಟ ಪ್ರಾರಂಭಿಸಿ',
                'get_hint': 'ಸುಳಿಸು ಪಡೆ',
                'hint_used': 'ಸುಳಿಸು ಬಳಸಿದೆ',
                'correct': 'ಸರಿ!',
                'try_again': 'ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ',
                
                # Video Reading
                'select_video': 'ವೀಡಿಯೋ ಆಯ್ಕೆ ಮಾಡಿಸಿ',
                'upload_video': 'ವೀಡಿಯೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿಸಿ',
                'record_video': 'ವೀಡಿಯೋ ರೆಕಾರ್ಡ್ ಮಾಡಿಸಿ',
                'current_text': 'ಪ್ರಸ್ತುತ ಪಠ್ಯ',
                'previous': 'ಹಿಂದಿನ',
                'next': 'ಮುಂದಿನ',
                'page_of': 'ಪುಟ {current} / {total}',
                'parent_mode': 'ಪೋಷಕಿ ಮೋಡ್',
                'child_mode': 'ಮಕ್ಕಿ ಮೋಡ್',
                
                # General
                'welcome': 'ಸ್ವಾಗತ',
                'loading': 'ಲೋಡ್ ಆಗುತ್ತುದಿದೆ...',
                'error': 'ದೋಷ',
                'success': 'ಯಶಸವ',
                'warning': 'ಎಚ್ಚರಿಕೆ',
                'info': 'ಮಾಹಿತಿ',
                'save': 'ಉಳಿಸಿ',
                'cancel': 'ರದ್ದ್ ಮಾಡಿಸಿ',
                'delete': 'ಅಳಿಸಿ',
                'edit': 'ಸಂಪಾದಿಸಿ',
                'view': 'ನೋಡಿ',
                'settings': 'ಸೆಟ್ಟಿಂಗ್ಗಳು',
                'help': 'ಸಹಾಯ',
                'about': 'ಕುರಿದು',
                'contact': 'ಸಂಪರ್ಕ ಮಾಡಿ',
                'logout': 'ಲಾಗ್‌ಔಟ್',
            },
            
            'te': {  # Telugu
                # Navigation
                'home': 'హోమ్',
                'detection': 'గుర్తింత',
                'therapy': 'థెరపీ',
                'games': 'ఆటలు',
                'progress': 'ప్రోగ్రెస్',
                'video_reading': 'వీడియో రీడింగ్',
                'eye_tracking_demo': 'ఐ ట్రాకింగ్ డెమో',
                
                # User Profile
                'name': 'పేరు',
                'age': 'వయస్సు',
                'language': 'భాష',
                'edit_profile': 'ప్రొఫైల్ సవదించేస్',
                'save_profile': 'ప్రొఫైల్ భద్దండి',
                
                # Detection Page
                'eye_detective_game': 'ఐ డిటెక్టివ్ ఆట',
                'track_eyes_reading': 'చదువుతున్నపుడు మీ కళ్లలను ట్రాక్ చేయండి!',
                'real_time_tracker': 'రియల్-టైమ్ ఐ ట్రాకింగ్',
                'word_detective': 'పద డిటెక్టివ్',
                'letter_artist': 'అక్షర కళాయిని',
                'camera_setup': 'కెమెరా సెటప్',
                'start_tracking': 'ట్రాకింగ్ ప్రారంభిసి',
                'stop_tracking': 'ట్రాకింగ్ ఆపివించేసి',
                'reset_tracking': 'రీసెట్ చేయండి',
                'tracking_stats': 'ట్రాకింగ్ గణాంకాలు',
                'fps': 'FPS',
                'eye_positions': 'కళ్లల స్థానాలు',
                'tracker': 'ట్రాకర్',
                'confidence': 'విశ్వాస',
                'heatmap': 'హీట్‌మ్యాప్',
                'no_heatmap_data': 'ఇంకా హీట్‌మ్యాప్ డేటా లేదు',
                
                # Games
                'word_game': 'పద ఆట',
                'drawing': '�్రాయింగ్',
                'letter_artist': 'అక్షర కళాయిని',
                'submit_guess': 'అంచనా భాదండి',
                'new_word': 'కొత్త పద',
                'start_new_game': 'కొత్త ఆట ప్రారంభిసి',
                'get_hint': 'సూచన తీసుకోండి',
                'hint_used': 'సూచన తీసుకో వాడింది',
                'correct': 'సరై!',
                'try_again': 'మళ్ళీ ప్రయత్నిసి',
                
                # Video Reading
                'select_video': 'వీడియో ఎంచుకోండి',
                'upload_video': 'వీడియో అప్‌లోడ్ చేయండి',
                'record_video': 'వీడియో రికార్డ్ చేయండి',
                'current_text': 'ప్రస్తుత టెక్స్ట్',
                'previous': 'ముందిన',
                'next': 'తరువతు',
                'page_of': 'పేజీ {current} / {total}',
                'parent_mode': 'తల్లిదారు మోడ్',
                'child_mode': '�ిల్లిదారు మోడ్',
                
                # General
                'welcome': 'స్వాగతం',
                'loading': 'లోడ్ అవుతుంతుతుంది...',
                'error': 'లోపం',
                'success': 'విజయవ',
                'warning': 'హెచ్చరిక',
                'info': 'సమాహితి',
                'save': 'భద్దండి',
                'cancel': 'రద్ద్ చేయండి',
                'delete': 'తొలగించు',
                'edit': 'సవదించేస్',
                'view': 'చూడి',
                'settings': 'సెట్టింగ్‌లు',
                'help': 'సహాయ',
                'about': 'గురించు',
                'contact': 'సంపర్క చేయండి',
                'logout': 'లాగ్‌అవుట్',
            },
            
            'ta': {  # Tamil
                # Navigation
                'home': 'வீடு',
                'detection': 'கண்டற்ப்பு',
                'therapy': 'சிகிசை',
                'games': 'விளையாட்டுகள்',
                'progress': 'முன்னேற்று',
                'video_reading': 'வீடியோ ரீடிங்',
                'eye_tracking_demo': 'கண் டிராக்கிங் டெமோ',
                
                # User Profile
                'name': 'பெயர்',
                'age': 'வயது',
                'language': 'மொழி',
                'edit_profile': 'சுயரசைதியை',
                'save_profile': 'சுயரசைதியை',
                
                # Detection Page
                'eye_detective_game': 'கண் டிராக்கிங் விளையாட்',
                'track_eyes_reading': 'படிக்கும் போதும் உங்களை கண்கற்ப்பு!',
                'real_time_tracker': 'ரியல்-டைம் கண் டிராக்கிங்',
                'word_detective': 'வார்டு டிடெக்டிவ்',
                'letter_artist': 'எழுத்துர் கலைஞர்',
                'camera_setup': 'கேமரா அமைப்பு',
                'start_tracking': 'கண்கற்ப்பை தொடங்கு',
                'stop_tracking': 'கண்கற்ப்பை நிறுத்து',
                'reset_tracking': 'மீண்டு செய்ய',
                'tracking_stats': 'கண்கற்ப்பு புள்ளியல்கள்',
                'fps': 'FPS',
                'eye_positions': 'கண்களின் நிலைகள்',
                'tracker': 'கண்கற்ப்பி',
                'confidence': 'நம்பகள்',
                'heatmap': 'ஹீட்மேப்',
                'no_heatmap_data': 'இன்னும் ஹீட்மேப் தரவில்லை',
                
                # Games
                'word_game': 'வார்டு விளையாட்',
                'drawing': 'வரைப்பு',
                'letter_artist': 'எழுத்துர் கலைஞர்',
                'submit_guess': 'ஊக்கனை சமர்ப்பு',
                'new_word': 'புதிய வார்டு',
                'start_new_game': 'புதிய விளையாட் தொடங்கு',
                'get_hint': 'குறிப்பு பெறு',
                'hint_used': 'குறிப்பு பயன்றுள்',
                'correct': 'சரி!',
                'try_again': 'மீண்டு முயற்சு',
                
                # Video Reading
                'select_video': 'வீடியோ தேர்ந்தெடு',
                'upload_video': 'வீடியோ பதிவேற்று',
                'record_video': 'வீடியோ பதிவு',
                'current_text': 'தற்போடும் உரை',
                'previous': 'முன்னது',
                'next': 'அடுத்து',
                'page_of': 'பக்கம் {current} / {total}',
                'parent_mode': 'பெற்றர் முறை',
                'child_mode': 'குழந்து முறை',
                
                # General
                'welcome': 'வரவுகிறது',
                'loading': 'ஏற்றுகிறது...',
                'error': 'பிழை',
                'success': 'வெற்றிக்காட்சி',
                'warning': 'எச்சரிக்கை',
                'info': 'தகவல்',
                'save': '�ேமிக்கு',
                'cancel': 'ரத்து செய்ய',
                'delete': 'நீக்கு',
                'edit': 'திருத்துரை',
                'view': 'பார்க்கு',
                'settings': 'அமைப்புகள்',
                'help': 'உதவி',
                'about': 'பற்றி',
                'contact': 'தொடர்பு',
                'logout': 'வெளியேற்று',
            },
            
            'es': {  # Spanish
                # Navigation
                'home': 'Inicio',
                'detection': 'Detección',
                'therapy': 'Terapia',
                'games': 'Juegos',
                'progress': 'Progreso',
                'video_reading': 'Lectura de Video',
                'eye_tracking_demo': 'Demo de Seguimiento Ocular',
                
                # User Profile
                'name': 'Nombre',
                'age': 'Edad',
                'language': 'Idioma',
                'edit_profile': 'Editar Perfil',
                'save_profile': 'Guardar Perfil',
                
                # Detection Page
                'eye_detective_game': 'Juego de Detección Ocular',
                'track_eyes_reading': '¡Rastrea tus ojos mientras lees!',
                'real_time_tracker': 'Seguimiento Ocular en Tiempo Real',
                'word_detective': 'Detective de Palabras',
                'letter_artist': 'Artista de Letras',
                'camera_setup': 'Configuración de Cámara',
                'start_tracking': 'Iniciar Seguimiento',
                'stop_tracking': 'Detener Seguimiento',
                'reset_tracking': 'Reiniciar Seguimiento',
                'tracking_stats': 'Estadísticas de Seguimiento',
                'fps': 'FPS',
                'eye_positions': 'Posiciones Oculares',
                'tracker': 'Rastreador',
                'confidence': 'Confianza',
                'heatmap': 'Mapa de Calor',
                'no_heatmap_data': 'Sin datos de mapa de calor aún',
                
                # Games
                'word_game': 'Juego de Palabras',
                'drawing': 'Dibujo',
                'letter_artist': 'Artista de Letras',
                'submit_guess': 'Enviar Respuesta',
                'new_word': 'Palabra Nueva',
                'start_new_game': 'Iniciar Juego Nuevo',
                'get_hint': 'Obtener Pista',
                'hint_used': 'Pista Usada',
                'correct': '¡Correcto!',
                'try_again': 'Intentar de Nuevo',
                
                # Video Reading
                'select_video': 'Seleccionar Video',
                'upload_video': 'Subir Video',
                'record_video': 'Grabar Video',
                'current_text': 'Texto Actual',
                'previous': 'Anterior',
                'next': 'Siguiente',
                'page_of': 'Página {current} de {total}',
                'parent_mode': 'Modo Padre',
                'child_mode': 'Modo Niño',
                
                # General
                'welcome': 'Bienvenido',
                'loading': 'Cargando...',
                'error': 'Error',
                'success': 'Éxito',
                'warning': 'Advertencia',
                'info': 'Información',
                'save': 'Guardar',
                'cancel': 'Cancelar',
                'delete': 'Eliminar',
                'edit': 'Editar',
                'view': 'Ver',
                'settings': 'Configuración',
                'help': 'Ayuda',
                'about': 'Acerca de',
                'contact': 'Contacto',
                'logout': 'Cerrar Sesión',
            },
            
            'mr': {  # Marathi
                # Navigation
                'home': 'होम',
                'detection': 'शोध',
                'therapy': 'थेरपी',
                'games': 'खेळ',
                'progress': 'प्रगती',
                'video_reading': 'व्हिडिओ रीडिंग',
                'eye_tracking_demo': 'डोळ ट्रॅकिंग डेमो',
                
                # User Profile
                'name': 'नाव',
                'age': 'वय',
                'language': 'भाषा',
                'edit_profile': 'प्रोफाइल संपादित करा',
                'save_profile': 'प्रोफाइल जतन करा',
                
                # Detection Page
                'eye_detective_game': 'डोळ डिटेक्टिव गेम',
                'track_eyes_reading': 'वाचतान्ना तुमच्या डोळे ट्रॅक करा!',
                'real_time_tracker': 'रियल-टाईम डोळ ट्रॅकिंग',
                'word_detective': 'शब्द डिटेक्टिव',
                'letter_artist': 'अक्षर कलाकार',
                'camera_setup': 'कॅमेरा सेटअप',
                'start_tracking': 'ट्रॅकिंग सुरू करा',
                'stop_tracking': 'ट्रॅकिंग थांबा',
                'reset_tracking': 'रीसेट करा',
                'tracking_stats': 'ट्रॅकिंग आकडे',
                'fps': 'FPS',
                'eye_positions': 'डोळांची स्थिती',
                'tracker': 'ट्रॅकर',
                'confidence': 'विश्वास',
                'heatmap': 'हीटमॅप',
                'no_heatmap_data': 'अजून हीटमॅप डेटा नाही',
                
                # Games
                'word_game': 'शब्द खेळ',
                'drawing': 'रेखाणे',
                'letter_artist': 'अक्षर कलाकार',
                'submit_guess': 'उत्तर द्या',
                'new_word': 'नवीन शब्द',
                'start_new_game': 'नवीन खेळ सुरू करा',
                'get_hint': 'संकेत घे',
                'hint_used': 'संकेत वापरला',
                'correct': 'बरोबर!',
                'try_again': 'पुन्हा प्रयत्न करा',
                
                # Video Reading
                'select_video': 'व्हिडीओ निवडा',
                'upload_video': 'व्हिडीओ अपलोड करा',
                'record_video': 'व्हिडीओ रेकॉर्ड करा',
                'current_text': 'वर्तमान टेक्स्ट',
                'previous': 'मागील',
                'next': 'पुढील',
                'page_of': 'पृष्ठ {current} / {total}',
                'parent_mode': 'पॅरेंट मोड',
                'child_mode': 'चाइल्ड मोड',
                
                # General
                'welcome': 'स्वागत',
                'loading': 'लोड होत आहे...',
                'error': 'त्रुटी',
                'success': 'यशस्व',
                'warning': 'चेतावनी',
                'info': 'माहिती',
                'save': 'जतन करा',
                'cancel': 'रद्द करा',
                'delete': 'हटवा',
                'edit': 'संपादित करा',
                'view': 'बघा',
                'settings': 'सेटिंग्ज',
                'help': 'मदत',
                'about': 'बद्दल',
                'contact': 'संपर्क करा',
                'logout': 'लॉगआउट',
            },
            
            'pa': {  # Punjabi
                # Navigation
                'home': 'ਘਰ',
                'detection': 'ਪਤਾਰ',
                'therapy': 'ਥੈਰਪੀ',
                'games': 'ਖੇਡਾਂ',
                'progress': 'ਤਰੱਕੀ',
                'video_reading': 'ਵੀਡੀਓ ਰੀਡਿੰਗ',
                'eye_tracking_demo': 'ਅੱਖ ਟਰੈਕਿੰਗ ਡੈਮੋ',
                
                # User Profile
                'name': 'ਨਾਂ',
                'age': 'ਉਮਰ',
                'language': 'ਭਾਸ਼ਾ',
                'edit_profile': 'ਪ੍ੋਫਾਈਲ ਸੋਧ',
                'save_profile': 'ਪ੍ੋਫਾਈਲ ਬਚਾਓ',
                
                # Detection Page
                'eye_detective_game': 'ਅੱਖ ਡਿਟੈਕਟਿਵ ਖੇਡ',
                'track_eyes_reading': 'ਪੜ੍ਦੇ ਦੌਰਾਨੇ ਆਪਣੇਂ ਟਰੈਕ ਕਰੋ!',
                'real_time_tracker': 'ਰੀਅਲ-ਟਾਈਮ ਅੱਖ ਟਰੈਕਿੰਗ',
                'word_detective': 'ਸ਼ਬਦ ਡਿਟੈਕਟਿਵ',
                'letter_artist': 'ਅੱਖਰ ਕਲਾਕਾਰ',
                'camera_setup': 'ਕੈਮਰਾ ਸੈਟਅੱਪ',
                'start_tracking': 'ਟਰੈਕਿੰਗ ਸ਼ੁਰੂ ਕਰੋ',
                'stop_tracking': 'ਟਰੈਕਿੰਗ ਰੋਕੋ',
                'reset_tracking': 'ਰੀਸੈਟ ਕਰੋ',
                'tracking_stats': 'ਟਰੈਕਿੰਗ ਅੰਕੜਾਤ',
                'fps': 'FPS',
                'eye_positions': 'ਅੱਖਾਂ ਦੀਆਂਦਰਾਂ',
                'tracker': 'ਟਰੈਕਰ',
                'confidence': 'ਵਿਸ਼ਵਾਸ',
                'heatmap': 'ਹੀਟਮੈਪ',
                'no_heatmap_data': 'ਹਾਲੇ ਹੀਟਮੈਪ ਡਾਤਾ ਨਹੀਂ',
                
                # Games
                'word_game': 'ਸ਼ਬਦ ਖੇਡ',
                'drawing': 'ਡਰਾਇੰਗ',
                'letter_artist': 'ਅੱਖਰ ਕਲਾਕਾਰ',
                'submit_guess': 'ਜਵਾਬ ਭੇਜੋ',
                'new_word': 'ਨਵਾਂ ਸ਼ਬਦ',
                'start_new_game': 'ਨਵਾਂ ਖੇਡ ਸ਼ੁਰੂ ਕਰੋ',
                'get_hint': 'ਸੰਕੇਤ ਲਓ',
                'hint_used': 'ਸੰਕੇਤ ਵਰਤਿਆ',
                'correct': 'ਸਹੀ!',
                'try_again': 'ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ',
                
                # Video Reading
                'select_video': 'ਵੀਡੀਓ ਚੁਣੋ',
                'upload_video': 'ਵੀਡੀਓ ਅੱਪਲੋਡ ਕਰੋ',
                'record_video': 'ਵੀਡੀਓ ਰਿਕਾਰਡ ਕਰੋ',
                'current_text': 'ਮੌਜੂਦਾ ਟੈਕਸਟ',
                'previous': 'ਪਿਛਲਾ',
                'next': 'ਅਗਲਾ',
                'page_of': 'ਸਫ਼ਾ {current} / {total}',
                'parent_mode': 'ਮਾਪ ਮੋਡ',
                'child_mode': 'ਬੱਚਾ ਮੋਡ',
                
                # General
                'welcome': 'ਜੀ ਆਇਆਦ ਹੈ',
                'loading': 'ਲੋਡ ਹੋ ਰਿਹਾ ਹੈ...',
                'error': 'ਗਲਤੀ',
                'success': 'ਸਫਲਤਾ',
                'warning': '�ੇਤਾਵਨੀ',
                'info': 'ਜਾਣਕਾਰੀ',
                'save': 'ਬਚਾਓ',
                'cancel': 'ਰੱਦ ਕਰੋ',
                'delete': 'ਮਿਟਾਓ',
                'edit': 'ਸੋਧ',
                'view': 'ਵੇਖੋ',
                'settings': 'ਸੈਟਿੰਗਜ਼',
                'help': 'ਮਦਦ',
                'about': 'ਬਾਰੇ',
                'contact': 'ਸੰਪਰਕ ਕਰੋ',
                'logout': 'ਲਾਗਆਉਟ',
            }
        }
        
        self.language_names = {
            'en': 'English',
            'hi': 'हिंदी (Hindi)',
            'kn': 'ಕನ್ನಡ (Kannada)',
            'te': 'తెలుగు (Telugu)',
            'ta': 'தமிழ் (Tamil)',
            'es': 'Español (Spanish)',
            'mr': 'मराठी (Marathi)',
            'pa': 'ਪੰਜਾਬੀ (Punjabi)'
        }
        
        self.current_language = 'en'
    
    def get_translation(self, key, language_code=None, default=None):
        """Get translation for a key in specified language"""
        if language_code is None:
            language_code = self.current_language
        
        if language_code in self.translations and key in self.translations[language_code]:
            return self.translations[language_code][key]
        elif language_code in self.translations and key in self.translations['en']:
            return self.translations['en'][key]
        elif default is not None:
            return default
        else:
            return key
    
    def set_language(self, language_code):
        """Set current language"""
        if language_code in self.translations:
            self.current_language = language_code
            return True
        return False
    
    def get_language_name(self, language_code):
        """Get display name for language code"""
        return self.language_names.get(language_code, language_code.upper())
    
    def get_available_languages(self):
        """Get list of available languages"""
        return list(self.translations.keys())
    
    def get_language_options(self):
        """Get language options for selectbox"""
        return {code: name for code, name in self.language_names.items()}

# Global translator instance
translator = MultilingualTranslator()

def get_translation(key, language_code=None, default=None):
    """Global translation function"""
    return translator.get_translation(key, language_code, default)

def set_language(language_code):
    """Global set language function"""
    return translator.set_language(language_code)
