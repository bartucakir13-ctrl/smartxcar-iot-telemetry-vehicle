// Sayfadaki bilgi ekranlarını JS'ye tanıtıyoruz (Pin tanımlamak gibi)
const silecekBilgi = document.getElementById("silecek-bilgi");
const farBilgi = document.getElementById("far-bilgi");

// Raspberry Pi'ye komut gönderme fonksiyonu (Gerçek donanımda burası çalışacak)
function piSinyalGonder(komut, deger) {
    // Şimdilik sadece tarayıcı konsoluna (F12) yazdırıyoruz.
    // İleride buraya fetch('http://pi-ip-adresi/' + komut + '/' + deger) gelecek.
    console.log("Raspberry Pi'ye giden komut -> " + komut + ": " + deger);
}

// --- SİLECEK BUTONLARI ---
document.getElementById("btn-sil-kapa").addEventListener("click", function() {
    silecekBilgi.innerText = "Kapalı";
    piSinyalGonder("silecek", 0); // 0 = Kapalı PWM
});

document.getElementById("btn-sil-yavas").addEventListener("click", function() {
    silecekBilgi.innerText = "Yavaş";
    piSinyalGonder("silecek", 80); // Yavaş PWM
});

document.getElementById("btn-sil-orta").addEventListener("click", function() {
    silecekBilgi.innerText = "Orta";
    piSinyalGonder("silecek", 150); // Orta PWM
});

document.getElementById("btn-sil-hizli").addEventListener("click", function() {
    silecekBilgi.innerText = "Hızlı";
    piSinyalGonder("silecek", 255); // Tam gaz PWM
});

// --- FAR BUTONLARI ---
document.getElementById("btn-far-ac").addEventListener("click", function() {
    farBilgi.innerText = "Açık";
    piSinyalGonder("far", "acik"); 
});

document.getElementById("btn-far-kapa").addEventListener("click", function() {
    farBilgi.innerText = "Kapalı";
    piSinyalGonder("far", "kapali"); 
});

document.getElementById("btn-far-oto").addEventListener("click", function() {
    farBilgi.innerText = "Oto (LDR)";
    piSinyalGonder("far", "otomatik"); 
});

// --- DÖRTLÜ FLAŞÖR ---
let dortluAcikMi = false; // Sistemin o anki durumunu tutan değişken
document.getElementById("btn-dortlu").addEventListener("click", function() {
    dortluAcikMi = !dortluAcikMi; // Durumu tersine çevir
    
    if(dortluAcikMi) {
        piSinyalGonder("dortlu", "acik");
        alert("Dörtlüler Yandı! (Simülasyon)");
    } else {
        piSinyalGonder("dortlu", "kapali");
    }
});