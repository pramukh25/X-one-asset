DELIMITER $$

CREATE PROCEDURE sp_create_inventory(
    IN p_asset_type VARCHAR(100),
    IN p_make_model VARCHAR(200),
    IN p_configuration VARCHAR(500),
    IN p_serial_number VARCHAR(100),
    IN p_location VARCHAR(100),
    IN p_purchase_date DATE,
    IN p_warranty_start DATE,
    IN p_warranty_end DATE,
    IN p_is_commissioned TINYINT
)
BEGIN
    DECLARE v_existing_count INT DEFAULT 0;
    DECLARE v_asset_type_exists INT DEFAULT 0;
    
    -- Check if serial number already exists
    SELECT COUNT(*) INTO v_existing_count
    FROM inventory_table_dev
    WHERE serial_number = p_serial_number;
    
    IF v_existing_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Serial number already exists in inventory';
    END IF;
    
    -- Insert new inventory item
    INSERT INTO inventory_table_dev (
        asset_type,
        make_model,
        configuration,
        serial_number,
        location,
        purchase_date,
        warranty_start,
        warranty_end,
        is_commissioned
    ) VALUES (
        p_asset_type,
        p_make_model,
        p_configuration,
        p_serial_number,
        p_location,
        p_purchase_date,
        p_warranty_start,
        p_warranty_end,
        IFNULL(p_is_commissioned, 0)
    );
    
    -- Update asset_type_count table
    -- Check if asset type exists in count table
    SELECT COUNT(*) INTO v_asset_type_exists
    FROM asset_type_count
    WHERE asset_type = p_asset_type;
    
    IF v_asset_type_exists > 0 THEN
        -- Increment existing count
        UPDATE asset_type_count
        SET asset_count = asset_count + 1
        WHERE asset_type = p_asset_type;
    ELSE
        -- Insert new asset type with count 1
        INSERT INTO asset_type_count (asset_type, asset_count)
        VALUES (p_asset_type, 1);
    END IF;
    
    -- Return the created record ID
    SELECT LAST_INSERT_ID() AS id;
    
END$$

DELIMITER ;
