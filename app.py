import streamlit as st
import pandas as pd

# Sayfa tasarımı
st.set_page_config(page_title="AI Kalori Asistanı", page_icon="⚖️")

# 1. VERİ YÜKLEME VE ÖN İŞLEME (Preprocessing)
@st.cache_data
def load_data():
    # Render'da hata almamak için dosya adının birebir aynı olduğundan emin ol
    df = pd.read_csv('Food and Calories - Sheet1.csv')
    # Kalori sütununu temizleme: '60 cal' -> 60
    df['Calories'] = df['Calories'].str.replace(' cal', '').astype(int)
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Veri dosyası yüklenemedi: {e}")

# 2. ARAYÜZ (Giriş Bölümü)
st.title("🤖 AI Destekli Kalori Takip Sistemi")
st.markdown("Kişisel verilerinize göre günlük ihtiyacınızı hesaplar ve takibini yapar.")

# Sol Panel - Kullanıcı Bilgileri
st.sidebar.header("Kullanıcı Profili")
kilo = st.sidebar.number_input("Kilonuz (kg)", 40, 200, 75)
boy = st.sidebar.number_input("Boyunuz (cm)", 120, 220, 175)
yas = st.sidebar.number_input("Yaşınız", 10, 100, 25)
cinsiyet = st.sidebar.selectbox("Cinsiyet", ["Erkek", "Kadın"])

# Basit Regresyon Mantığı (BMR Hesaplama)
if cinsiyet == "Erkek":
    hedef = (10 * kilo) + (6.25 * boy) - (5 * yas) + 5
else:
    hedef = (10 * kilo) + (6.25 * boy) - (5 * yas) - 161

st.sidebar.info(f"Günlük Kalori Hedefiniz: **{hedef:.0f} kcal**")

# 3. YEMEK SEÇİMİ VE HESAPLAMA
st.header("🍽️ Bugün Ne Yedin?")

# Arama ve Seçme
yemek_listesi = df['Food'].tolist()
secilen_yemek = st.selectbox("Yemek seçin veya aratın (İngilizce):", [""] + yemek_listesi)

# Oturum Durumu (Toplam kaloriyi hafızada tutmak için)
if 'toplam' not in st.session_state:
    st.session_state.toplam = 0

if secilen_yemek:
    satir = df[df['Food'] == secilen_yemek].iloc[0]
    st.warning(f"Seçilen: {satir['Food']} | Porsiyon: {satir['Serving']} | Kalori: {satir['Calories']} kcal")
    
    if st.button("Listeye Ekle"):
        st.session_state.toplam += satir['Calories']
        st.success(f"{secilen_yemek} eklendi!")

# 4. GÖRSELLEŞTİRME VE SONUÇ
st.divider()
kalan = hedef - st.session_state.toplam

c1, c2, c3 = st.columns(3)
c1.metric("Hedef", f"{hedef:.0f}")
c2.metric("Alınan", f"{st.session_state.toplam}")
c3.metric("Kalan", f"{kalan:.0f}")

if kalan < 0:
    st.error("⚠️ Hedefinizi aştınız!")
elif st.session_state.toplam > 0:
    st.balloons()
    st.success("Harika! Hedefinize uygun ilerliyorsunuz.")

if st.button("Günü Sıfırla"):
    st.session_state.toplam = 0
    st.rerun()