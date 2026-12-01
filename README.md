# He thong Quan ly Thu vien - MSSV 2324802010318

## Kien truc he thong
Nginx (Port 80) -> Gunicorn (127.0.0.1:8000) -> Python Flask -> PostgreSQL (127.0.0.1:5432)

## Huong dan cai dat tren Ubuntu Server 24.04 / 26.04
1. Cai dat goi can thiet:
   `sudo apt update && sudo apt install -y python3-venv python3-pip postgresql nginx ufw git`
2. Tao CSDL `libdb` va user `libuser` trong PostgreSQL.
3. Clone repo vao `/opt/myapp`, tao moi truong ao `.venv` va cai `requirements.txt`.
4. Tao file `.env` tu `.env.example` (chmod 600) va chay `flask --app wsgi init-db`.
5. Cau hinh `systemd` cho Gunicorn va `Nginx` reverse proxy cong 80.
6. Bat tuong lua `ufw` cho phep cong 22 (mang noi bo) va cong 80.
