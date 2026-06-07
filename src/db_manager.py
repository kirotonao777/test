"""数据库操作封装模块"""
import hashlib
import mysql.connector
from src.config import get_connection


class DBManager:
    """封装所有数据库操作，支持断线自动重连"""

    def __init__(self, connection, config=None):
        self.conn = connection
        self.config = config

    def _ensure_connection(self):
        """检查连接是否存活，断线则自动重连"""
        try:
            if self.conn is None or not self.conn.is_connected():
                if self.config:
                    self.conn = get_connection(self.config)
                else:
                    raise mysql.connector.errors.OperationalError(
                        "MySQL Connection not available and no config to reconnect.")
        except mysql.connector.errors.OperationalError:
            if self.config:
                self.conn = get_connection(self.config)
            else:
                raise

    # ==================== 登录验证 ====================

    def verify_login(self, admin_id, password):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT admin_name, admin_pwd FROM admin WHERE admin_id = %s",
            (admin_id,)
        )
        row = cursor.fetchone()
        cursor.close()
        if row is None:
            return False, "工号不存在！"
        md5_input = hashlib.md5(password.encode()).hexdigest()
        if md5_input != row["admin_pwd"]:
            return False, "密码错误！"
        return True, row["admin_name"]

    # ==================== 管理员管理 ====================

    def get_admins(self):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT admin_id, admin_name, phone FROM admin ORDER BY admin_id")
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def add_admin(self, admin_id, admin_name, phone):
        self._ensure_connection()
        pwd = hashlib.md5(admin_id.encode()).hexdigest()
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO admin (admin_id, admin_name, admin_pwd, phone) VALUES (%s, %s, %s, %s)",
            (admin_id, admin_name, pwd, phone)
        )
        self.conn.commit()
        cursor.close()

    def update_admin(self, old_admin_id, new_admin_id, admin_name, phone):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE admin SET admin_id = %s, admin_name = %s, phone = %s WHERE admin_id = %s",
            (new_admin_id, admin_name, phone, old_admin_id)
        )
        self.conn.commit()
        cursor.close()

    def delete_admin(self, admin_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM admin WHERE admin_id = %s", (admin_id,))
        self.conn.commit()
        cursor.close()

    # ==================== 宿舍楼管理 ====================

    def get_buildings(self):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT b.building_id, b.building_name, b.floors, b.admin_id, a.admin_name "
            "FROM building b LEFT JOIN admin a ON b.admin_id = a.admin_id "
            "ORDER BY b.building_id"
        )
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def add_building(self, building_id, building_name, floors, admin_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO building (building_id, building_name, floors, admin_id) VALUES (%s, %s, %s, %s)",
            (building_id, building_name, floors, admin_id or None)
        )
        self.conn.commit()
        cursor.close()

    def update_building(self, building_id, building_name, floors, admin_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE building SET building_name = %s, floors = %s, admin_id = %s WHERE building_id = %s",
            (building_name, floors, admin_id or None, building_id)
        )
        self.conn.commit()
        cursor.close()

    def delete_building(self, building_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM building WHERE building_id = %s", (building_id,))
        self.conn.commit()
        cursor.close()

    # ==================== 房间管理 ====================

    def get_rooms(self, building_id=None):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        if building_id:
            cursor.execute(
                "SELECT room_id, room_no, capacity, create_date, building_id "
                "FROM room WHERE building_id = %s ORDER BY room_no",
                (building_id,)
            )
        else:
            cursor.execute(
                "SELECT room_id, room_no, capacity, create_date, building_id "
                "FROM room ORDER BY building_id, room_no"
            )
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def add_room(self, room_no, capacity, building_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO room (room_no, capacity, building_id) VALUES (%s, %s, %s)",
            (room_no, capacity, building_id)
        )
        self.conn.commit()
        cursor.close()

    def update_room(self, room_id, room_no, capacity, building_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE room SET room_no = %s, capacity = %s, building_id = %s WHERE room_id = %s",
            (room_no, capacity, building_id, room_id)
        )
        self.conn.commit()
        cursor.close()

    def delete_room(self, room_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM room WHERE room_id = %s", (room_id,))
        self.conn.commit()
        cursor.close()

    # ==================== 学生管理 ====================

    def get_students(self, room_id=None):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        if room_id:
            cursor.execute(
                "SELECT stu_id, stu_name, gender, major, phone, checkin_date, room_id "
                "FROM student WHERE room_id = %s ORDER BY stu_id",
                (room_id,)
            )
        else:
            cursor.execute(
                "SELECT stu_id, stu_name, gender, major, phone, checkin_date, room_id "
                "FROM student ORDER BY stu_id"
            )
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def add_student(self, stu_id, stu_name, gender, major, phone, room_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO student (stu_id, stu_name, gender, major, phone, checkin_date, room_id) "
            "VALUES (%s, %s, %s, %s, %s, CURDATE(), %s)",
            (stu_id, stu_name, gender, major, phone, room_id)
        )
        self.conn.commit()
        cursor.close()

    def update_student(self, stu_id, stu_name, gender, major, phone, room_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE student SET stu_name=%s, gender=%s, major=%s, phone=%s, room_id=%s "
            "WHERE stu_id=%s",
            (stu_name, gender, major, phone, room_id, stu_id)
        )
        self.conn.commit()
        cursor.close()

    def delete_student(self, stu_id):
        self._ensure_connection()
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM student WHERE stu_id = %s", (stu_id,))
        self.conn.commit()
        cursor.close()

    # ==================== 信息查询 ====================

    def search_students(self, keyword):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        like = f"%{keyword}%"
        cursor.execute(
            "SELECT s.stu_id, s.stu_name, s.gender, s.major, s.phone, s.checkin_date, "
            "s.room_id, r.room_no, b.building_name "
            "FROM student s "
            "LEFT JOIN room r ON s.room_id = r.room_id "
            "LEFT JOIN building b ON r.building_id = b.building_id "
            "WHERE s.stu_id LIKE %s OR s.stu_name LIKE %s "
            "ORDER BY s.stu_id",
            (like, like)
        )
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def get_room_status(self):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM room_status_view")
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def get_building_stat(self, building_id):
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("CALL sp_building_stat(%s)", (building_id,))
        rows = cursor.fetchall()
        cursor.close()
        return rows

    def get_dashboard_stats(self):
        """返回仪表盘聚合统计数据"""
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)

        stats = {}

        cursor.execute("SELECT COUNT(*) AS cnt FROM building")
        stats["building_count"] = cursor.fetchone()["cnt"]

        cursor.execute("SELECT COUNT(*) AS cnt, IFNULL(SUM(capacity), 0) AS total_cap FROM room")
        row = cursor.fetchone()
        stats["room_count"] = row["cnt"]
        stats["total_capacity"] = row["total_cap"]

        cursor.execute("SELECT COUNT(*) AS cnt FROM student")
        stats["student_count"] = cursor.fetchone()["cnt"]

        cursor.execute(
            "SELECT b.building_name, COUNT(r.room_id) AS room_cnt, "
            "IFNULL(SUM(r.capacity), 0) AS capacity, "
            "IFNULL(SUM(rs.occ), 0) AS occupied "
            "FROM building b "
            "LEFT JOIN room r ON b.building_id = r.building_id "
            "LEFT JOIN ("
            "  SELECT room_id, COUNT(stu_id) AS occ FROM student GROUP BY room_id"
            ") rs ON r.room_id = rs.room_id "
            "GROUP BY b.building_id, b.building_name "
            "ORDER BY b.building_id"
        )
        stats["building_stats"] = cursor.fetchall()

        cursor.execute(
            "SELECT gender, COUNT(*) AS cnt FROM student "
            "WHERE gender IS NOT NULL AND gender != '' "
            "GROUP BY gender"
        )
        stats["gender_dist"] = cursor.fetchall()

        cursor.close()
        return stats

    def get_available_rooms(self, gender=None):
        """查询有空位的房间，同性别优先 + 空位多优先"""
        self._ensure_connection()
        cursor = self.conn.cursor(dictionary=True)
        if gender:
            cursor.execute(
                "SELECT r.room_id, r.room_no, r.capacity, b.building_name, "
                "COUNT(s.stu_id) AS occupied, "
                "r.capacity - COUNT(s.stu_id) AS available, "
                "MAX(CASE WHEN s.gender = %s THEN 1 ELSE 0 END) AS same_gender "
                "FROM room r "
                "JOIN building b ON r.building_id = b.building_id "
                "LEFT JOIN student s ON r.room_id = s.room_id "
                "GROUP BY r.room_id, r.room_no, r.capacity, b.building_name "
                "HAVING available > 0 "
                "ORDER BY same_gender DESC, available DESC",
                (gender,)
            )
        else:
            cursor.execute(
                "SELECT r.room_id, r.room_no, r.capacity, b.building_name, "
                "COUNT(s.stu_id) AS occupied, "
                "r.capacity - COUNT(s.stu_id) AS available "
                "FROM room r "
                "JOIN building b ON r.building_id = b.building_id "
                "LEFT JOIN student s ON r.room_id = s.room_id "
                "GROUP BY r.room_id, r.room_no, r.capacity, b.building_name "
                "HAVING available > 0 "
                "ORDER BY available DESC"
            )
        rows = cursor.fetchall()
        cursor.close()
        return rows
