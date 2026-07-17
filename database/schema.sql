-- Clinica Regional "Salud Integral"
-- Esquema real de la base de datos de citas (MariaDB, servidor FreePBX)
-- Obtenido con: mysql -u clinica_user -p -e "SHOW CREATE TABLE clinica.citas\G"

CREATE DATABASE IF NOT EXISTS clinica;
USE clinica;

CREATE TABLE `citas` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `paciente` varchar(100) DEFAULT NULL,
  `fecha` varchar(50) DEFAULT NULL,
  `hora` varchar(50) DEFAULT NULL,
  `estado_confirmacion` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Registro de prueba utilizado durante la validacion del laboratorio
INSERT INTO citas (id, paciente, fecha, hora, estado_confirmacion)
VALUES (12345, 'Juan Perez', '2026-10-15', '10:30', 'Pendiente');

-- Usuario dedicado para el script AGI (reemplazar la contrasena por una propia)
CREATE USER IF NOT EXISTS 'clinica_user'@'localhost' IDENTIFIED BY 'CHANGE_ME';
GRANT SELECT, UPDATE ON clinica.citas TO 'clinica_user'@'localhost';
FLUSH PRIVILEGES;
