-- ============================================
-- 宿舍管理系统 - 完整建库脚本
-- DBMS: MySQL (InnoDB, utf8mb4)
-- 运行方式: Navicat → 新建查询 → 粘贴全部 → 运行
-- ============================================

-- 1. 建库
DROP DATABASE IF EXISTS dormitory_system;
CREATE DATABASE dormitory_system
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE dormitory_system;

-- ============================================
-- 2. 建表
-- ============================================

-- 2.1 管理员表
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS room;
DROP TABLE IF EXISTS building;
DROP TABLE IF EXISTS admin;

CREATE TABLE admin (
    admin_id   VARCHAR(15)  PRIMARY KEY  COMMENT '工号，主键',
    admin_name VARCHAR(20)  NOT NULL     COMMENT '姓名',
    admin_pwd  VARCHAR(32)  NOT NULL     COMMENT '登录密码，MD5加密',
    phone      VARCHAR(15)               COMMENT '联系电话'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='管理员表';

-- 2.2 宿舍楼表
CREATE TABLE building (
    building_id   VARCHAR(5)   PRIMARY KEY  COMMENT '楼号，主键',
    building_name VARCHAR(30)  NOT NULL     COMMENT '楼名',
    floors        INT          NOT NULL     COMMENT '层数',
    admin_id      VARCHAR(15)               COMMENT '管理员工号，外键',
    FOREIGN KEY (admin_id) REFERENCES admin(admin_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宿舍楼表';

-- 2.3 房间表
CREATE TABLE room (
    room_id     INT          PRIMARY KEY AUTO_INCREMENT  COMMENT '房间编号，主键，自增',
    room_no     VARCHAR(10)  NOT NULL                    COMMENT '房间号',
    capacity    INT          NOT NULL DEFAULT 4          COMMENT '容纳人数',
    create_date DATE         DEFAULT (CURDATE())         COMMENT '录入日期',
    building_id VARCHAR(5)   NOT NULL                    COMMENT '楼号，外键',
    FOREIGN KEY (building_id) REFERENCES building(building_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='房间表';

-- 2.4 学生表
CREATE TABLE student (
    stu_id       VARCHAR(15)  PRIMARY KEY  COMMENT '学号，主键',
    stu_name     VARCHAR(20)  NOT NULL     COMMENT '姓名',
    gender       CHAR(1)                   COMMENT '性别',
    major        VARCHAR(50)               COMMENT '专业',
    phone        VARCHAR(15)               COMMENT '联系电话',
    checkin_date DATE         DEFAULT (CURDATE())  COMMENT '入住日期',
    room_id      INT                       COMMENT '房间编号，外键',
    FOREIGN KEY (room_id) REFERENCES room(room_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生表';

-- ============================================
-- 3. 视图：房间状态视图
-- ============================================
DROP VIEW IF EXISTS room_status_view;

CREATE VIEW room_status_view AS
SELECT
    r.room_id          AS 房间编号,
    b.building_name    AS 所属楼栋,
    r.room_no          AS 房间号,
    r.capacity         AS 容纳人数,
    COUNT(s.stu_id)    AS 实住人数,
    r.capacity - COUNT(s.stu_id) AS 空位数
FROM room r
JOIN building b ON r.building_id = b.building_id
LEFT JOIN student s ON r.room_id = s.room_id
GROUP BY r.room_id, r.room_no, r.capacity, b.building_name
ORDER BY b.building_name, r.room_no;

-- ============================================
-- 4. 触发器
-- ============================================
DROP TRIGGER IF EXISTS trg_check_room_full;

DELIMITER //

CREATE TRIGGER trg_check_room_full
BEFORE INSERT ON student
FOR EACH ROW
BEGIN
    DECLARE v_capacity INT DEFAULT 0;
    DECLARE v_occupied INT DEFAULT 0;

    SELECT capacity INTO v_capacity
    FROM room
    WHERE room_id = NEW.room_id;

    SELECT COUNT(*) INTO v_occupied
    FROM student
    WHERE room_id = NEW.room_id;

    IF v_occupied >= v_capacity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = '该房间已满，无法办理入住！';
    END IF;
END //

DROP TRIGGER IF EXISTS trg_before_delete_room//

CREATE TRIGGER trg_before_delete_room
BEFORE DELETE ON room
FOR EACH ROW
BEGIN
    DECLARE v_count INT DEFAULT 0;

    SELECT COUNT(*) INTO v_count
    FROM student
    WHERE room_id = OLD.room_id;

    IF v_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = '该房间尚有学生入住，请先办理退宿后再删除！';
    END IF;
END //

DELIMITER ;

-- ============================================
-- 5. 存储过程：按楼栋统计
-- ============================================
DROP PROCEDURE IF EXISTS sp_building_stat;

DELIMITER //

CREATE PROCEDURE sp_building_stat(IN p_building_id VARCHAR(5))
BEGIN
    SELECT
        b.building_id                     AS 楼号,
        b.building_name                   AS 楼名,
        b.floors                          AS 层数,
        COUNT(rs.room_id)                 AS 房间数,
        IFNULL(SUM(rs.capacity), 0)       AS 应住人数,
        IFNULL(SUM(rs.occupied), 0)       AS 实住人数,
        IFNULL(SUM(rs.capacity) - SUM(rs.occupied), 0) AS 空位数
    FROM building b
    LEFT JOIN (
        SELECT r.room_id, r.building_id, r.capacity,
               COUNT(s.stu_id) AS occupied
        FROM room r
        LEFT JOIN student s ON r.room_id = s.room_id
        GROUP BY r.room_id, r.building_id, r.capacity
    ) rs ON b.building_id COLLATE utf8mb4_unicode_ci = rs.building_id
    WHERE b.building_id COLLATE utf8mb4_unicode_ci = p_building_id
    GROUP BY b.building_id, b.building_name, b.floors;
END //

DELIMITER ;

-- ============================================
-- 6. 插入测试数据（可选）
-- ============================================
INSERT INTO admin VALUES ('2024001', '张三', MD5('2024001'), '13800000001');
INSERT INTO admin VALUES ('2024002', '李四', MD5('2024002'), '13800000002');

INSERT INTO building VALUES ('B01', '学生1号公寓', 6, '2024001');
INSERT INTO building VALUES ('B02', '学生2号公寓', 5, '2024002');

INSERT INTO room (room_no, capacity, building_id) VALUES ('101', 4, 'B01');
INSERT INTO room (room_no, capacity, building_id) VALUES ('102', 4, 'B01');
INSERT INTO room (room_no, capacity, building_id) VALUES ('201', 4, 'B02');

INSERT INTO student VALUES ('2024001001', '王五', '男', '计算机科学', '13900000001', CURDATE(), 1);
INSERT INTO student VALUES ('2024001002', '赵六', '男', '计算机科学', '13900000002', CURDATE(), 1);
INSERT INTO student VALUES ('2024001003', '孙七', '女', '软件工程',   '13900000003', CURDATE(), 2);

-- ============================================
-- 7. 验证
-- ============================================
-- 查看视图
SELECT * FROM room_status_view;

-- 测试存储过程
CALL sp_building_stat('B01');
