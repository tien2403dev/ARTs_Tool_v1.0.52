import requests
from requests import Request
BASE_URL = "http://107.11.192.45"

LOGIN_URL = f"{BASE_URL}/DATA/Ajax_UserLoginGet.asp"
import time

MAIL_URL = "http://107.11.192.45/IMS/DATA/Ajax_MailSend.asp"

class MailService:

    def __init__(self):

        self.session = None

        self.user_info = None

        self.cookies = {}

        self.is_logged_in = False


    def login(self, user_id, password):

        session = requests.Session()

        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": f"{BASE_URL}/",
            "Origin": BASE_URL,
            "Content-Type": "application/x-www-form-urlencoded"
        }

        payload = {
            "STR_LAN": "vn",
            "CD_USER": user_id,
            "STR_PASS": password
        }

        r = session.post(
            LOGIN_URL,
            data=payload,
            headers=headers,
            timeout=10
        )

        # ==========================================
        # HTTP CHECK
        # ==========================================
        if r.status_code != 200:
            return False, "HTTP Error"

        text = r.content.decode("utf-8", errors="ignore")

        # ==========================================
        # FAIL DETECTION (IMPORTANT)
        # ==========================================
        lower_text = text.lower()

        if "fail" in lower_text or "invalid" in lower_text or "error" in lower_text:
            return False, "Login failed: wrong username or password"

        # ==========================================
        # PARSE RESPONSE
        # ==========================================
        info = text.split("</>")

        if len(info) < 11:
            return False, f"Login failed: invalid response structure ({len(info)})"

        # ==========================================
        # EXTRACT DATA
        # ==========================================
        login_user_id = info[0]
        emp_no = info[1]
        name_en = info[2]
        org_code = info[3]
        org_en = info[4]
        name_vn = info[9]
        org_vn = info[10]

        # ==========================================
        # FINAL VALIDATION
        # ==========================================
        if not login_user_id or not emp_no:
            return False, "Login failed: empty user data"

        # ==========================================
        # CREATE COOKIES
        # ==========================================
        cookies = {

            "ck_Lan": "vn",
            "ck_Pattern": "2U",

            "ck_cdUser": login_user_id,
            "ck_noEmp": emp_no,

            "ck_strName_en": name_en,
            "ck_strName_ko": name_en,
            "ck_strName_vn": name_en,

            "ck_cdOrg": org_code,

            "ck_strOrg_en": org_en,
            "ck_strOrg_ko": org_en,
            "ck_strOrg_vn": org_en,

            "ck_strTel": "",
            "ck_strHp": "",
            "ck_strEmail": "",

            # ===== MRP =====
            "ck_Mrp_Lan": "vn",

            "ck_Mrp_cdUser": login_user_id,
            "ck_Mrp_noEmp": emp_no,

            "ck_Mrp_strName_en": name_en,
            "ck_Mrp_strName_ko": name_en,
            "ck_Mrp_strName_vn": name_en,

            "ck_Mrp_cdOrg": org_code,

            "ck_Mrp_strOrg_en": org_en,
            "ck_Mrp_strOrg_ko": org_en,
            "ck_Mrp_strOrg_vn": org_en,

            "ck_Mrp_strTel": "",
            "ck_Mrp_strHp": "",
            "ck_Mrp_strEmail": ""
        }

        for key, value in cookies.items():
            session.cookies.set(key, value)

        # ==========================================
        # SAVE STATE
        # ==========================================
        self.cookies = cookies
        self.session = session

        self.user_info = {
            "user_id": login_user_id,
            "emp_no": emp_no,
            "name_en": name_en,
            "org_code": org_code,
            "org_en": org_en,
            "name_vn": name_vn,
            "org_vn": org_vn
        }

        self.is_logged_in = True

        return True, self.user_info

    def ensure_login(self, user_id, password):

        # nếu chưa có session hoặc chưa login → login
        if not self.session or not self.is_logged_in:
            return self.login(user_id, password)

        # nếu session tồn tại nhưng user khác → login lại
        if self.user_info and self.user_info["user_id"] != user_id:
            self.clear_session()
            return self.login(user_id, password)

        return True, self.user_info

    def build_receiver_string(self, receivers):

        receiver_list = []

        for emp_id, name in receivers:
            receiver_list.append(
                f"TO^{emp_id}^{name} ({emp_id})"
            )

        return "|".join(receiver_list)

    def send_mail(self, receivers, subject, html, text):

        try:
            if not self.is_logged_in:
                return False, "Please login first."

            str_to = self.build_receiver_string(receivers)

            cd_mst = str(int(time.time() * 1000)) + self.user_info["user_id"]

            payload = {

                "CD_MST": cd_mst,

                "STR_LEN": "vn",

                "CD_USER": self.user_info["user_id"],

                "STR_USER": self.user_info["name_vn"],

                "CD_TYPE": "Send",

                "CD_IMPORTANT": "0",

                "STR_SUBJECT": subject,

                "CNT_ATTACH": "0",

                "SIZE_MAIL": "100",

                "STR_HTML": html,

                "STR_TEXT": text,

                "STR_TO": str_to,

                "STR_CC": "",

                "STR_BC": "",

                "NEW_ATTACH": "",

                "DEL_ATTACH": "",

                "OLD_ATTACH": "",

                "CD_STATUS": "Y"

            }

            from urllib.parse import urlencode

            body = urlencode(payload, encoding="utf-8")

            headers = {
                "User-Agent": "Mozilla/5.0",
                "Referer": "http://107.11.192.45/IMS/Write.html",
                "Origin": "http://107.11.192.45",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest"
            }

            # ============================
            # Build request trước khi gửi
            # ============================

            from requests import Request

            req = Request(
                "POST",
                MAIL_URL,
                data=body.encode("utf-8"),
                headers=headers
            )

            prepared = self.session.prepare_request(req)

            # ============================
            # Gửi request
            # ============================

            r = self.session.send(
                prepared,
                timeout=20
            )

            return True, r.text

        except Exception as e:
            import traceback
            traceback.print_exc()
            return False, str(e)

    def clear_session(self):

        self.session = None
        self.user_info = None
        self.cookies = {}
        self.is_logged_in = False