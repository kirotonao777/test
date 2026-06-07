-- ============================================
-- 宿舍管理系统 - 数据重置脚本
-- 运行方式: Navicat → 打开此文件 → 运行
-- 功能: 清空并重建测试数据，修复存储过程COLLATE问题
-- ============================================

USE dormitory_system;

-- ============================================
-- 1. 清空所有数据（按外键顺序）
-- ============================================
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE student;
TRUNCATE TABLE room;
TRUNCATE TABLE building;
TRUNCATE TABLE admin;
SET FOREIGN_KEY_CHECKS = 1;

-- 重置 room 自增 ID
ALTER TABLE room AUTO_INCREMENT = 1;

-- ============================================
-- 2. 插入管理员（3人）
-- ============================================
INSERT INTO admin (admin_id, admin_name, admin_pwd, phone) VALUES
('2024001', '张三', MD5('2024001'), '13800000001'),
('2024002', '李四', MD5('2024002'), '13800000002'),
('2024003', '王丽', MD5('2024003'), '13800000003');

-- ============================================
-- 3. 插入宿舍楼（3栋）
-- ============================================
INSERT INTO building (building_id, building_name, floors, admin_id) VALUES
('B01', '学生1号公寓', 6, '2024001'),
('B02', '学生2号公寓', 5, '2024002'),
('B03', '学生3号公寓', 7, '2024003');

-- ============================================
-- 4. 插入房间（8间）
-- B01: 3间 × 4人 = 12人
-- B02: 2间 × 6人 = 12人
-- B03: 3间 × 4人 = 12人
-- 总计: 8间, 应住36人
-- ============================================
INSERT INTO room (room_no, capacity, building_id) VALUES
('101', 4, 'B01'),   -- room_id = 1
('102', 4, 'B01'),   -- room_id = 2
('103', 4, 'B01'),   -- room_id = 3
('201', 6, 'B02'),   -- room_id = 4
('202', 6, 'B02'),   -- room_id = 5
('301', 4, 'B03'),   -- room_id = 6
('302', 4, 'B03'),   -- room_id = 7
('303', 4, 'B03');   -- room_id = 8

-- ============================================
-- 5. 插入学生（9人，已删除2024001006郑十）
--
-- B01-101 (room_id=1): 2人  ← 不超容量(4)
-- B01-102 (room_id=2): 2人
-- B01-103 (room_id=3): 1人
-- B02-201 (room_id=4): 2人  ← 不超容量(6)
-- B02-202 (room_id=5): 1人
-- B03-301 (room_id=6): 1人  ← 不超容量(4)
-- B03-302 (room_id=7): 0人
-- B03-303 (room_id=8): 0人
-- 总计: 9人
-- ============================================
INSERT INTO student (stu_id, stu_name, gender, major, phone, checkin_date, room_id) VALUES
('2024001001', '王五',   '男', '计算机科学', '13900000001', CURDATE(), 1),
('2024001002', '赵六',   '男', '计算机科学', '13900000002', CURDATE(), 1),
('2024001003', '孙七',   '女', '软件工程',   '13900000003', CURDATE(), 2),
('2024001004', '周八',   '女', '软件工程',   '13900000004', CURDATE(), 2),
('2024001005', '吴九',   '男', '网络工程',   '13900000005', CURDATE(), 3),
('2024001007', '郑十一', '男', '信息安全',   '13900000007', CURDATE(), 4),
('2024001008', '冯十二', '女', '信息安全',   '13900000008', CURDATE(), 4),
('2024001009', '陈十三', '男', '数据科学',   '13900000009', CURDATE(), 5),
('2024001010', '褚十四', '女', '数据科学',   '13900000010', CURDATE(), 6);

-- ============================================
-- 6. 修复存储过程（添加COLLATE避免编码冲突）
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
-- 7. 数据验证
-- ============================================
SELECT '====== 管理员表 ======' AS '';
SELECT * FROM admin;

SELECT '====== 宿舍楼表 ======' AS '';
SELECT * FROM building;

SELECT '====== 房间表 ======' AS '';
SELECT * FROM room ORDER BY room_id;

SELECT '====== 学生表 ======' AS '';
SELECT * FROM student ORDER BY stu_id;

SELECT '====== 房间状态视图 ======' AS '';
SELECT * FROM room_status_view;

SELECT '====== B01 楼栋统计 (预期: 3间/应住12/实住5/空位7) ======' AS '';
CALL sp_building_stat('B01');

SELECT '====== B02 楼栋统计 (预期: 2间/应住12/实住3/空位9) ======' AS '';
CALL sp_building_stat('B02');

SELECT '====== B03 楼栋统计 (预期: 3间/应住12/实住1/空位11) ======' AS '';
CALL sp_building_stat('B03');
