-- phpMyAdmin SQL Dump
-- version 5.2.1deb3
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Waktu pembuatan: 23 Des 2025 pada 13.17
-- Versi server: 8.0.44-0ubuntu0.24.04.2
-- Versi PHP: 8.3.6

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `python_edupay`
--

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_invoice`
--

CREATE TABLE `tbl_invoice` (
  `id_invoice` int NOT NULL,
  `no_invoice` varchar(255) NOT NULL,
  `id_siswa` int NOT NULL,
  `id_tagihan` int NOT NULL,
  `total` int NOT NULL,
  `tgl` varchar(255) NOT NULL,
  `kode_unik` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_invoice`
--

INSERT INTO `tbl_invoice` (`id_invoice`, `no_invoice`, `id_siswa`, `id_tagihan`, `total`, `tgl`, `kode_unik`) VALUES
(21, 'INV/14/05112025/1762321007', 14, 1, 2510000, '05-11-2025', 10),
(22, 'INV/14/05112025/1762321007', 14, 2, 2510000, '05-11-2025', 10),
(23, 'INV/15/06112025/1762395604', 15, 3, 1270000, '06-11-2025', 29),
(25, 'INV/14/17112025/1763345948', 14, 5, 1250000, '17-11-2025', 225),
(28, 'INV/14/17112025/1763347773', 14, 4, 1250000, '17-11-2025', 132),
(29, 'INV/15/11122025/1765387131', 15, 7, 1250000, '11-12-2025', 87);

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_jurusan`
--

CREATE TABLE `tbl_jurusan` (
  `id_jurusan` int NOT NULL,
  `nama_jurusan` varchar(255) NOT NULL,
  `kode_jurusan` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_jurusan`
--

INSERT INTO `tbl_jurusan` (`id_jurusan`, `nama_jurusan`, `kode_jurusan`) VALUES
(1, 'Teknik Komputer dan Jaringan', 'tkj'),
(2, 'Rekayasa Perangkat Lunak', 'rpl'),
(3, 'Keperawatan', 'kep');

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_kelas`
--

CREATE TABLE `tbl_kelas` (
  `id_kelas` int NOT NULL,
  `nama_kelas` varchar(255) NOT NULL,
  `id_jurusan` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_kelas`
--

INSERT INTO `tbl_kelas` (`id_kelas`, `nama_kelas`, `id_jurusan`) VALUES
(2, 'X TKJ 1', 1),
(3, 'X RPL 1', 2),
(4, 'X TKJ 2', 1);

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_keranjang`
--

CREATE TABLE `tbl_keranjang` (
  `id_keranjang` int NOT NULL,
  `id_siswa` int NOT NULL,
  `id_tagihan` int NOT NULL,
  `total` int DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_kopsurat`
--

CREATE TABLE `tbl_kopsurat` (
  `id_kopsurat` int NOT NULL,
  `gambar` varchar(255) NOT NULL,
  `tanda_tangan` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_kopsurat`
--

INSERT INTO `tbl_kopsurat` (`id_kopsurat`, `gambar`, `tanda_tangan`) VALUES
(1, 'Screenshot_from_2025-11-21_14-39-10.png', 'TandaTangan.png');

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_siswa`
--

CREATE TABLE `tbl_siswa` (
  `id_siswa` int NOT NULL,
  `nama_lengkap` varchar(255) NOT NULL,
  `no_hp` varchar(255) NOT NULL,
  `jenis_kelamin` enum('laki-laki','perempuan') NOT NULL,
  `tanggal_lahir` date NOT NULL,
  `id_jurusan` int NOT NULL,
  `nisn` int NOT NULL,
  `nik` int NOT NULL,
  `id_tahun` int NOT NULL,
  `id_kelas` int DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_siswa`
--

INSERT INTO `tbl_siswa` (`id_siswa`, `nama_lengkap`, `no_hp`, `jenis_kelamin`, `tanggal_lahir`, `id_jurusan`, `nisn`, `nik`, `id_tahun`, `id_kelas`) VALUES
(14, 'Arin Diagara', '083163167460', 'perempuan', '2025-10-01', 1, 123321, 123321, 1, 2),
(15, 'Steven Sopojarwo', '083163167460', 'laki-laki', '2025-10-01', 1, 123322, 123322, 1, 2),
(16, 'Budi Center', '083170165995', 'laki-laki', '2025-11-01', 1, 123323, 123323, 1, 2),
(28, 'Irpan', '08123321312', 'laki-laki', '2024-10-01', 1, 123325, 123325, 1, 2);

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_tagihan`
--

CREATE TABLE `tbl_tagihan` (
  `id_tagihan` int NOT NULL,
  `id_siswa` int NOT NULL,
  `nama_tagihan` varchar(255) NOT NULL,
  `jumlah` int NOT NULL,
  `tahun_ajaran` varchar(255) NOT NULL,
  `tanggal` date DEFAULT NULL,
  `status` enum('Belum Lunas','Proses','Lunas','Batal') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT 'Belum Lunas'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_tagihan`
--

INSERT INTO `tbl_tagihan` (`id_tagihan`, `id_siswa`, `nama_tagihan`, `jumlah`, `tahun_ajaran`, `tanggal`, `status`) VALUES
(1, 14, 'SPP Agustus 2025', 1250000, '2025/2026', '2025-08-01', 'Proses'),
(2, 14, 'SPP September 2025', 1260000, '2025/2026', '2025-09-01', 'Proses'),
(3, 15, 'SPP Agustus 2025', 1270000, '2025/2026', '2025-08-01', 'Lunas'),
(4, 14, 'SPP Oktober 2025', 1250000, '2025/2026', '2025-10-01', 'Proses'),
(5, 14, 'SPP November 2025', 1250000, '2025/2026', '2025-11-01', 'Proses'),
(7, 15, 'SPP Oktober 2025', 1250000, '2025/2026', '2025-10-01', 'Proses'),
(8, 16, 'SPP Agustus 2025', 1250000, '2025/2026', '2025-08-01', 'Belum Lunas');

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_tahunajaran`
--

CREATE TABLE `tbl_tahunajaran` (
  `id_tahun` int NOT NULL,
  `tahun_ajaran` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_tahunajaran`
--

INSERT INTO `tbl_tahunajaran` (`id_tahun`, `tahun_ajaran`) VALUES
(1, '2025/2026'),
(2, '2026/2027');

-- --------------------------------------------------------

--
-- Struktur dari tabel `tbl_user`
--

CREATE TABLE `tbl_user` (
  `id_user` int NOT NULL,
  `id_siswa` int DEFAULT NULL,
  `username` varchar(255) NOT NULL,
  `nisn` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('user','petugas','admin') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT 'user'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data untuk tabel `tbl_user`
--

INSERT INTO `tbl_user` (`id_user`, `id_siswa`, `username`, `nisn`, `password`, `role`) VALUES
(16, NULL, 'admin', 'admin@gmail.com', 'scrypt:32768:8:1$3AGnDpNvRXpqnzfu$c85eaca0a5f32e039e91791131c60e86d8d12e87780ec9b078f7d64f3791230fb6e474ac8ce52a509eda6ed11632cb2b4627dbced485fbb3d5e3bdc2c8ea9938', 'admin'),
(18, 14, 'Arin Diagara', '123321', 'scrypt:32768:8:1$DcHbLHnpqS5uS7hZ$f811b78f60b944cfabfcd18d013ce1779db26f75a1204f8f3cc8b7a163dddb6faf8b1bc572860765ba886db6db1401efbbfaab84fc7145de7d1f09c17862842a', 'user'),
(19, 15, 'Steven Sopojarwo', '123322', 'scrypt:32768:8:1$xxe4YcUeD89sODfW$81c106a2ce8e0f7b418f03d539b536a8daea90e317a85445101fea0034a1c102a98b07e01492c8d4eefdaa992a64cd57b151024154c7c13ab1b6f2e14b23ec21', 'user'),
(21, 16, 'Budi Center', '123323', 'scrypt:32768:8:1$4usxxHXSagtAoNTj$d63b8791f520b42291f0fa2a3a85e884aeaddbff15f806791d8491163e16ebf8d48ec70ab56297143c2daa84d846e683f64dcacc1cea7fe812f55cdeb6a10316', 'user'),
(24, NULL, 'petugas1', 'petugas@gmail.com', 'scrypt:32768:8:1$FftpvWeH8Yx3Rg7K$cee16fc5055eb1182b3bf38fd64e0e03c42cfbb25441ec6ee17d3b1db961eab59bf195a53dd777bf98a5486b7993bdd377f3d243d85e86e71c48062d8a6055fc', 'petugas'),
(25, 28, 'Irpan', '123325', 'scrypt:32768:8:1$oXVPwNu8xwrm50tX$6644864c74852e476eb6fa501e1f226e4882852467cbe6c8858d4814f8d1e0a8a5496f64eaa49ee7995bdc0d23c1c410bc3e78bf3c5e9e0c297be5561f0fe415', 'user');

--
-- Indexes for dumped tables
--

--
-- Indeks untuk tabel `tbl_invoice`
--
ALTER TABLE `tbl_invoice`
  ADD PRIMARY KEY (`id_invoice`),
  ADD KEY `id_tagihan` (`id_tagihan`),
  ADD KEY `id_siswa` (`id_siswa`);

--
-- Indeks untuk tabel `tbl_jurusan`
--
ALTER TABLE `tbl_jurusan`
  ADD PRIMARY KEY (`id_jurusan`);

--
-- Indeks untuk tabel `tbl_kelas`
--
ALTER TABLE `tbl_kelas`
  ADD PRIMARY KEY (`id_kelas`),
  ADD KEY `id_jurusan` (`id_jurusan`);

--
-- Indeks untuk tabel `tbl_keranjang`
--
ALTER TABLE `tbl_keranjang`
  ADD PRIMARY KEY (`id_keranjang`),
  ADD KEY `id_siswa` (`id_siswa`),
  ADD KEY `id_tagihan` (`id_tagihan`);

--
-- Indeks untuk tabel `tbl_kopsurat`
--
ALTER TABLE `tbl_kopsurat`
  ADD PRIMARY KEY (`id_kopsurat`);

--
-- Indeks untuk tabel `tbl_siswa`
--
ALTER TABLE `tbl_siswa`
  ADD PRIMARY KEY (`id_siswa`),
  ADD KEY `jurusan` (`id_jurusan`),
  ADD KEY `id_tahun` (`id_tahun`),
  ADD KEY `id_kelas` (`id_kelas`);

--
-- Indeks untuk tabel `tbl_tagihan`
--
ALTER TABLE `tbl_tagihan`
  ADD PRIMARY KEY (`id_tagihan`),
  ADD KEY `id_siswa` (`id_siswa`);

--
-- Indeks untuk tabel `tbl_tahunajaran`
--
ALTER TABLE `tbl_tahunajaran`
  ADD PRIMARY KEY (`id_tahun`);

--
-- Indeks untuk tabel `tbl_user`
--
ALTER TABLE `tbl_user`
  ADD PRIMARY KEY (`id_user`),
  ADD KEY `id_siswa` (`id_siswa`);

--
-- AUTO_INCREMENT untuk tabel yang dibuang
--

--
-- AUTO_INCREMENT untuk tabel `tbl_invoice`
--
ALTER TABLE `tbl_invoice`
  MODIFY `id_invoice` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=30;

--
-- AUTO_INCREMENT untuk tabel `tbl_jurusan`
--
ALTER TABLE `tbl_jurusan`
  MODIFY `id_jurusan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT untuk tabel `tbl_kelas`
--
ALTER TABLE `tbl_kelas`
  MODIFY `id_kelas` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT untuk tabel `tbl_keranjang`
--
ALTER TABLE `tbl_keranjang`
  MODIFY `id_keranjang` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=89;

--
-- AUTO_INCREMENT untuk tabel `tbl_kopsurat`
--
ALTER TABLE `tbl_kopsurat`
  MODIFY `id_kopsurat` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT untuk tabel `tbl_siswa`
--
ALTER TABLE `tbl_siswa`
  MODIFY `id_siswa` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=29;

--
-- AUTO_INCREMENT untuk tabel `tbl_tagihan`
--
ALTER TABLE `tbl_tagihan`
  MODIFY `id_tagihan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=16;

--
-- AUTO_INCREMENT untuk tabel `tbl_tahunajaran`
--
ALTER TABLE `tbl_tahunajaran`
  MODIFY `id_tahun` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT untuk tabel `tbl_user`
--
ALTER TABLE `tbl_user`
  MODIFY `id_user` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=26;

--
-- Ketidakleluasaan untuk tabel pelimpahan (Dumped Tables)
--

--
-- Ketidakleluasaan untuk tabel `tbl_invoice`
--
ALTER TABLE `tbl_invoice`
  ADD CONSTRAINT `tbl_invoice_ibfk_1` FOREIGN KEY (`id_siswa`) REFERENCES `tbl_siswa` (`id_siswa`),
  ADD CONSTRAINT `tbl_invoice_ibfk_2` FOREIGN KEY (`id_tagihan`) REFERENCES `tbl_tagihan` (`id_tagihan`);

--
-- Ketidakleluasaan untuk tabel `tbl_kelas`
--
ALTER TABLE `tbl_kelas`
  ADD CONSTRAINT `tbl_kelas_ibfk_1` FOREIGN KEY (`id_jurusan`) REFERENCES `tbl_jurusan` (`id_jurusan`);

--
-- Ketidakleluasaan untuk tabel `tbl_keranjang`
--
ALTER TABLE `tbl_keranjang`
  ADD CONSTRAINT `tbl_keranjang_ibfk_1` FOREIGN KEY (`id_siswa`) REFERENCES `tbl_siswa` (`id_siswa`),
  ADD CONSTRAINT `tbl_keranjang_ibfk_2` FOREIGN KEY (`id_tagihan`) REFERENCES `tbl_tagihan` (`id_tagihan`);

--
-- Ketidakleluasaan untuk tabel `tbl_siswa`
--
ALTER TABLE `tbl_siswa`
  ADD CONSTRAINT `tbl_siswa_ibfk_3` FOREIGN KEY (`id_tahun`) REFERENCES `tbl_tahunajaran` (`id_tahun`),
  ADD CONSTRAINT `tbl_siswa_ibfk_4` FOREIGN KEY (`id_jurusan`) REFERENCES `tbl_jurusan` (`id_jurusan`),
  ADD CONSTRAINT `tbl_siswa_ibfk_5` FOREIGN KEY (`id_kelas`) REFERENCES `tbl_kelas` (`id_kelas`);

--
-- Ketidakleluasaan untuk tabel `tbl_tagihan`
--
ALTER TABLE `tbl_tagihan`
  ADD CONSTRAINT `tbl_tagihan_ibfk_1` FOREIGN KEY (`id_siswa`) REFERENCES `tbl_siswa` (`id_siswa`);

--
-- Ketidakleluasaan untuk tabel `tbl_user`
--
ALTER TABLE `tbl_user`
  ADD CONSTRAINT `tbl_user_ibfk_1` FOREIGN KEY (`id_siswa`) REFERENCES `tbl_siswa` (`id_siswa`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
