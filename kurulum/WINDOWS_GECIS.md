# Windows'a geçiş

**1. Programlar.** PowerShell aç, sırayla yapıştır:
```
winget install Git.Git
winget install GitHub.cli
winget install Python.Python.3.12
```
PowerShell'i kapatıp yeniden aç.

**2. Projeyi indir.** `gh auth login` tarayıcıdan GitHub girişini yaptırır.
```
gh auth login
gh auth setup-git
mkdir C:\projeler
cd C:\projeler
gh repo clone abdulkadirelaldi/modbus-rtu-ids
```
Klasör OneDrive içinde olmasın; eşitleme `.venv` ve kayıt dosyalarına karışır.

**3. Kur.** `C:\projeler\modbus-rtu-ids\kurulum\hp_kur.bat` dosyasına çift tıkla.

**4. Claude.** Editörüne Claude Code eklentisini kur, aynı hesapla gir ve **`modbus-rtu-ids`
klasörünü** aç (üst klasörü değil). Claude `CLAUDE.md` dosyasını kendiliğinden okur.

**5. İlk mesaj:**
> CLAUDE.md'yi ve kurulum/ONCE_BUNU_OKU.md'yi oku. Projeyi bana kısaca özetle, sonra hp_kur.bat
> çıktısını birlikte kontrol edelim. Donanım kurulumunda her seferinde tek adım ver, sonucu bekle.

**Kural:** Aynı anda tek bilgisayarda çalış. Başlarken `git pull`, bitirirken commit + push.
