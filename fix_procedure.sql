-- ============================================
-- 宿舍管理系统 - 存储过程修复
-- 运行方式: Navicat → 打开此文件 → 全部运行
-- 修复: SUM(capacity) 因 LEFT JOIN student 重复计算的问题
-- ============================================

USE dormitory_system;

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

-- 验证修复结果
SELECT 'B01 (预期: 应住12/实住5/空位7)' AS '';
CALL sp_building_stat('B01');

SELECT 'B02 (预期: 应住12/实住3/空位9)' AS '';
CALL sp_building_stat('B02');

SELECT 'B03 (预期: 应住12/实住1/空位11)' AS '';
CALL sp_building_stat('B03');
