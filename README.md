# Barq OS updates

<div dir="rtl">

كل إصدار من برق بينزل معاه تحديثه، وبيظهر لوحده في **الإعدادات ← النظام ← تحديثات النظام**. الإصدارات لحد 20261227 بتدوّر على التحديثات
هنا، واللي بعدها بتدوّر عليها في [إصدارات barq-os](https://github.com/ZiadAliGamal/barq-os/releases/latest) نفسها. عشان كده المستودع ده
بياخد قائمة آخر إصدار كل ساعة لوحده، ومفيش حاجة محتاجة تتعمل فيه بالإيد.

</div>

Every release of Barq OS comes with its update, and the computer offers it by itself under **Settings > System > System updates**.
Versions up to 20261227 look for updates here, later ones in the [releases of barq-os](https://github.com/ZiadAliGamal/barq-os/releases/latest)
themselves. So this repository takes over the list of the newest release every hour (`follow.py`), and nothing in it has to be done by hand.

Every update is signed with the key of whoever built the ISO, and a computer only takes one that is signed with the key it was
installed with.

- [What an update does, and how to go back](https://github.com/ZiadAliGamal/barq-os/blob/main/docs/install.md#7-updates)
- [How a release is made](https://github.com/ZiadAliGamal/barq-os/blob/main/docs/release.md)

## Changelog

### 20261227-1623

- **PUBG Mobile** بتفتح: فعّل **مترجم ARM** من مركز التطبيقات. وبيشغّل كمان التطبيقات القديمة المعمولة لـ ARM ‏32 بت.
- **Google Chrome** بيتثبت من ملفه الأصلي ويشتغل، نسخة Windows ونسخة Mac.
- برامج Mac أكتر بتفتح، ولو برنامج قفل على طول بيظهر لك إشعار بكده بدل ما تستنى.
- الإشعارات الجديدة بتظهر على الشمال مع العربي، وإشعار الفيديو أو الصوت الشغال له مكانه في الشريط من غير ما يغطي على حاجة.
- **Barq Connect** بقى في قائمة ابدأ.
- إصلاحات كتير جديدة في أساس النظام: الصوت والكاميرا وBluetooth وشاشات اللمس والطباعة والملفات.

- **PUBG Mobile** opens: turn on **ARM translator** in the App center. It also runs old apps made for 32-bit ARM.
- **Google Chrome** installs from its own file and works, both the one for Windows and the one for Mac.
- More Mac programs open, and one that closes at once says so in a notification.
- New notifications come from the left in languages from right to left, and the chip of a playing video or sound has its own place in the bar.
- **Barq Connect** is in the start menu.
- Many corrections in the base of the system: sound, cameras, Bluetooth, touch screens, printing and files.

### 20261226-2222

- أول إصدار من برق.

- The first release of Barq OS.
