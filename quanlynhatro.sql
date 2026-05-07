-- phpMyAdmin SQL Dump
-- version 5.2.2
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: May 07, 2026 at 03:57 PM
-- Server version: 8.4.3
-- PHP Version: 8.3.26

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `quanlynhatro`
--

-- --------------------------------------------------------

--
-- Table structure for table `cauhinh`
--

CREATE TABLE `cauhinh` (
  `ten_cau_hinh` varchar(50) NOT NULL,
  `gia_tri` int DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `cauhinh`
--

INSERT INTO `cauhinh` (`ten_cau_hinh`, `gia_tri`) VALUES
('gia_dien', 3800),
('gia_nuoc', 30000),
('phi_rac', 30000),
('phi_wifi', 80000),
('phi_xe', 100000);

-- --------------------------------------------------------

--
-- Table structure for table `hoadon`
--

CREATE TABLE `hoadon` (
  `id` int NOT NULL,
  `ma_phong` varchar(50) DEFAULT NULL,
  `thang` int DEFAULT NULL,
  `nam` int DEFAULT NULL,
  `dien_cu` int DEFAULT NULL,
  `dien_moi` int DEFAULT NULL,
  `nuoc_cu` int DEFAULT NULL,
  `nuoc_moi` int DEFAULT NULL,
  `tien_dien` int DEFAULT NULL,
  `tien_nuoc` int DEFAULT NULL,
  `tien_phong` int DEFAULT NULL,
  `tong_tien` int DEFAULT NULL,
  `trang_thai` varchar(50) DEFAULT 'Chưa thu',
  `han_thanh_toan` date DEFAULT NULL,
  `khach_da_bam_pay` tinyint(1) DEFAULT '0',
  `phi_rac` int DEFAULT '0',
  `phi_wifi` int DEFAULT '0',
  `phi_xe` int DEFAULT '0'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `hoadon`
--

INSERT INTO `hoadon` (`id`, `ma_phong`, `thang`, `nam`, `dien_cu`, `dien_moi`, `nuoc_cu`, `nuoc_moi`, `tien_dien`, `tien_nuoc`, `tien_phong`, `tong_tien`, `trang_thai`, `han_thanh_toan`, `khach_da_bam_pay`, `phi_rac`, `phi_wifi`, `phi_xe`) VALUES
(12, 'A101', 5, 2026, 12, 14, 25, 28, 7600, 90000, 1000000, 1307600, 'Đã thu', '2026-06-05', 0, 30000, 80000, 100000),
(13, 'A102', 5, 2026, 16, 18, 19, 25, 7600, 180000, 1000000, 1397600, 'Đã thu', '2026-06-05', 0, 30000, 80000, 100000);

-- --------------------------------------------------------

--
-- Table structure for table `khachthue`
--

CREATE TABLE `khachthue` (
  `cccd` varchar(20) NOT NULL,
  `ho_ten` varchar(50) NOT NULL,
  `ma_phong` varchar(10) NOT NULL,
  `la_dai_dien` tinyint(1) DEFAULT '0'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `khachthue`
--

INSERT INTO `khachthue` (`cccd`, `ho_ten`, `ma_phong`, `la_dai_dien`) VALUES
('012345678912', 'Sang', 'A101', 1),
('046206006789', 'duong', 'A102', 0),
('046206006798', 'nguyen huu duc', 'A102', 1),
('123456789012', 'le ngoc thuan', 'A102', 0),
('123456789013', 'trong quy', 'A102', 0);

-- --------------------------------------------------------

--
-- Table structure for table `phong`
--

CREATE TABLE `phong` (
  `ma_phong` varchar(10) NOT NULL,
  `gia_thue` int NOT NULL,
  `nguoi_dai_dien` varchar(50) DEFAULT NULL,
  `so_nguoi_hien_tai` int DEFAULT '0',
  `so_nguoi_toi_da` int DEFAULT '4',
  `trang_thai` varchar(20) DEFAULT 'Trống',
  `thoi_han_hop_dong` int DEFAULT '12',
  `ngay_bat_dau_thue` date DEFAULT NULL,
  `tien_coc` int DEFAULT '0'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `phong`
--

INSERT INTO `phong` (`ma_phong`, `gia_thue`, `nguoi_dai_dien`, `so_nguoi_hien_tai`, `so_nguoi_toi_da`, `trang_thai`, `thoi_han_hop_dong`, `ngay_bat_dau_thue`, `tien_coc`) VALUES
('A101', 1000000, 'Sang', 1, 4, 'Đang cho thuê', 5, '2026-05-07', 600000),
('A102', 1000000, 'nguyen huu duc', 4, 4, 'Đang cho thuê', 3, '2026-05-07', 500000),
('A103', 1500000, NULL, 0, 4, 'Trống', 12, '2026-05-07', 100000),
('A201', 1500000, NULL, 0, 4, 'Trống', 12, NULL, 0),
('B101', 2500000, NULL, 0, 4, 'Đang sửa chữa', 12, NULL, 0),
('B202', 1500000, NULL, 0, 3, 'Đang sửa chữa', 12, NULL, 0);

-- --------------------------------------------------------

--
-- Table structure for table `taikhoan`
--

CREATE TABLE `taikhoan` (
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` varchar(10) NOT NULL,
  `ma_phong` varchar(10) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `taikhoan`
--

INSERT INTO `taikhoan` (`username`, `password`, `role`, `ma_phong`) VALUES
('012345678912', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'user', 'A101'),
('046206006789', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'user', 'A102'),
('046206006798', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'user', 'A102'),
('123456789012', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'user', 'A102'),
('123456789013', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'user', 'A102'),
('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin', NULL);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `cauhinh`
--
ALTER TABLE `cauhinh`
  ADD PRIMARY KEY (`ten_cau_hinh`);

--
-- Indexes for table `hoadon`
--
ALTER TABLE `hoadon`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `khachthue`
--
ALTER TABLE `khachthue`
  ADD PRIMARY KEY (`cccd`),
  ADD KEY `ma_phong` (`ma_phong`);

--
-- Indexes for table `phong`
--
ALTER TABLE `phong`
  ADD PRIMARY KEY (`ma_phong`);

--
-- Indexes for table `taikhoan`
--
ALTER TABLE `taikhoan`
  ADD PRIMARY KEY (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `hoadon`
--
ALTER TABLE `hoadon`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `khachthue`
--
ALTER TABLE `khachthue`
  ADD CONSTRAINT `khachthue_ibfk_1` FOREIGN KEY (`ma_phong`) REFERENCES `phong` (`ma_phong`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
