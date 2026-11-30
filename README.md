# ABROAD

EV şarj istasyonu rezervasyon sistemi. Milestone 2 şemasının toplantıya hazır hali: 10 tablo, kısıtlar, örnek veri, ham SQL CRUD, 10 karmaşık sorgu ve MySQL'e bağlı bir Flask sayfası.

ORM yok. SQLite yok. Veritabanı MySQL 8.0.16 veya daha yeni, InnoDB, utf8mb4.

## İki repo

Bu repo (`dbprojprivate`) ortak çalışma kopyasıdır. Commitler bu bilgisayardaki `itu-itis26-isli23` hesabıyla atılır. Ekip tek bilgisayardan çalıştığı için geçmiş burada birikir.

Notlandırılan repo [ABROAD](https://github.com/itu-itis26-isli23/ABROAD) hesabıdır. Her üye yalnızca kendi dosyalarını, kendi GitHub hesabıyla, aşağıdaki günde oraya push eder. Başkasının dosyası onun adına push edilmez.

| Üye | Dosyalar | ABROAD'a push |
|---|---|---|
| Tufan Kaan İsli | `sql/schema/01_user.sql`, `sql/schema/05_vehicle.sql`, `sql/triggers/01_user_role_lock.sql` | 30 Kasım 2026 |
| Muhammed Eymen Aydın | `sql/schema/02_station_operator.sql`, `sql/schema/10_review.sql`, `sql/triggers/02_operator_role.sql`, `sql/triggers/07_review_completed_session.sql` | 30 Kasım 2026 |
| Muhammed Emin Adıyaman | `sql/schema/03_charging_station.sql`, `sql/schema/04_charging_point.sql` | 30 Kasım 2026 |
| Mert Arda Duran | `sql/schema/06_payment_method.sql`, `sql/schema/09_payment.sql`, `sql/procedures/03_assert_payment_owner.sql`, `sql/triggers/05_payment_insert.sql`, `sql/triggers/06_payment_update.sql` | 30 Kasım 2026 |
| Tuna Yıldız | `sql/schema/07_reservation.sql`, `sql/schema/08_charging_session.sql`, `sql/procedures/01_assert_reservation_refs.sql`, `sql/procedures/02_create_reservation.sql`, `sql/triggers/03_reservation_insert.sql`, `sql/triggers/04_reservation_update.sql` | 30 Kasım 2026 |
| Tufan Kaan İsli | `sql/seed/01_user.sql`, `sql/seed/05_vehicle.sql` | 1 Aralık 2026 |
| Muhammed Eymen Aydın | `sql/seed/02_station_operator.sql`, `sql/seed/10_review.sql` | 1 Aralık 2026 |
| Muhammed Emin Adıyaman | `sql/seed/03_charging_station.sql`, `sql/seed/04_charging_point.sql` | 1 Aralık 2026 |
| Mert Arda Duran | `sql/seed/06_payment_method.sql`, `sql/seed/09_payment.sql` | 1 Aralık 2026 |
| Tuna Yıldız | `sql/seed/07_reservation.sql`, `sql/seed/08_charging_session.sql` | 1 Aralık 2026 |
| Tufan Kaan İsli | `sql/schema/00_drop.sql`, `scripts/init_db.py`, `scripts/sql_exec.py`, `scripts/seed_model.py`, `scripts/test_sql_split.py` | 1 Aralık 2026 |
| Tufan Kaan İsli | `app/`, `templates/`, `run.py`, `sql/queries/flask_list_stations.sql`, `sql/queries/q09_vehicle_activity.sql`, `sql/queries/q10_dormant_users.sql`, `sql/crud/tufan_user_vehicle.sql` | 2 Aralık 2026 |
| Muhammed Emin Adıyaman | `sql/crud/emin_station_point.sql`, `sql/queries/q01_available_points.sql`, `sql/queries/q02_utilization.sql` | 2 Aralık 2026 |
| Tuna Yıldız | `sql/crud/tuna_reservation_session.sql`, `sql/queries/q03_peak_hours.sql`, `sql/queries/q04_cancel_rate.sql` | 2 Aralık 2026 |
| Mert Arda Duran | `sql/crud/mert_payment.sql`, `sql/queries/q05_monthly_revenue.sql`, `sql/queries/q06_payment_share.sql` | 2 Aralık 2026 |
| Muhammed Eymen Aydın | `sql/crud/eymen_operator_review.sql`, `sql/queries/q07_top_stations.sql`, `sql/queries/q08_operator_dashboard.sql` | 2 Aralık 2026 |

3 Aralık prova günüdür. Yeni dosya gerekmez. `init_db.py`, Flask sayfası, beş CRUD dosyası ve üç sorgu mysql istemcisinde bir kez çalıştırılır.

## Kurulum

MySQL 8 kurulur. Kök dizinde:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python scripts/init_db.py
python run.py
```

Tarayıcı: `http://127.0.0.1:5000/stations`

`.env` içindeki şifre `change-me` kalırsa Flask `1045 Access denied` verir. Bu makinedeki root şifresi `abroad` değeridir. `MYSQL_PASSWORD=abroad` yaz. `init_db.py` yalnızca `abroad` veritabanındaki proje tablolarını siler ve yeniden kurar.

Örnek hesapların şifresi `Test1234!` değeridir. Veritabanında bcrypt özeti durur.

Seed kurallarını ve MySQL testlerini çalıştırmak için:

```
python -m unittest discover -s tests -v
```

Bu makinede MySQL 9.7 LTS scoop ile kuruludur. Servis değildir. Sunucu kapalıysa ayrı bir terminalde `mysqld --console --port=3306` çalıştır. Yerel root şifresi `abroad` değeridir. `.env` repoya girmez.

## Toplantıda gösterilecekler

1. Milestone 2 ER diyagramı ve bu repodaki şema.
2. `SHOW CREATE TABLE` ile her üye kendi iki tablosunu açar.
3. Tarayıcıda `/stations`. Şehir filtresi `flask_list_stations.sql` sorgusunu çalıştırır.
4. Her üye `sql/crud` altındaki kendi dosyasını mysql istemcisinde `SOURCE` ile çalıştırır. İşlem `ROLLBACK` ile biter, seed bozulmaz.
5. Sorgular: Q-01, Q-04, Q-07, Q-10 satır döndürür. Diğerleri de seed üzerinde çalışır.
6. `git log` ve aşağıdaki 11 Aralık planı.

## 11 Aralık

Milestone 3 raporu ve route'lar bu tarihe kadar biter. Toplantıda bu bölüm kalan iş olarak anlatılır.

- Tufan: kayıt, giriş, profil, araç, admin hesap listesi, Q-09 ve Q-10 sayfaları.
- Emin: istasyon arama, nokta filtresi, operatör istasyon ve nokta formları, Q-01 ve Q-02.
- Tuna: rezervasyon açma ve iptal, oturum başlatma ve bitirme, Q-03 ve Q-04.
- Mert: ödeme yöntemi, ödeme, cüzdan yükleme, fatura, Q-05 ve Q-06.
- Eymen: operatör profili, yorum, operatör panosu, Q-07 ve Q-08.

Ham SQL kalır. Formlar Jinja şablonudur.

## MySQL sınırı

`Reservation` üzerine yazılan bir tetikleyici, aynı tabloyu okuyamaz (hata 1442). Çakışma kontrolü bu yüzden `sp_create_reservation` içindedir. Prosedür şarj noktasını kilitler, `confirmed` ve `in_progress` çakışmasını reddeder, sonra satırı ekler. Eklenen satır `trg_reservation_bi` ile araç sahibi, konnektör, istasyon durumu ve çalışma saatini denetler.

Aynı sınır `PaymentMethod.is_default` için de geçerlidir. Yeni varsayılan yöntem, aynı transaction içinde diğer satırların bayrağı kapatılarak yazılır. Mert'in CRUD dosyası bunu gösterir.

Seed, prosedürü değil doğrudan `INSERT` kullanır. `scripts/seed_model.py` çakışmasız satır üretir. Uygulama yeni rezervasyonu prosedürle açmalıdır.
