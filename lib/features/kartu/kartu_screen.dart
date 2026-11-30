import 'package:barcode_widget/barcode_widget.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/clay_backdrop.dart';
import '../../core/theme/clay_theme.dart';
import '../../core/theme/clay_widgets.dart';
import '../../data/models.dart';
import '../../providers.dart';

/// Kartu Saya — QR / barcode kartu siswa di layar ponsel.
///
/// Isinya kode yang sama dengan kartu cetak (`students.card_code`), jadi
/// layar ini bisa dipindai di tablet kios (tab Kartu) bila kartunya
/// tertinggal. Ponsel TIDAK memindai apa pun: absen tetap terjadi di
/// tablet sekolah, sehingga tidak bisa dilakukan dari rumah.
///
/// Akun orang tua melihat kartu setiap anaknya.
class KartuScreen extends ConsumerStatefulWidget {
  const KartuScreen({super.key});

  @override
  ConsumerState<KartuScreen> createState() => _KartuScreenState();
}

class _KartuScreenState extends ConsumerState<KartuScreen> {
  bool _qr = true;

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(currentUserProvider);
    final siswa = (user?.students ?? const <LinkedStudent>[])
        .where((s) => (s.cardCode ?? '').isNotEmpty)
        .toList();

    return ClayBackdrop(
      child: Scaffold(
        backgroundColor: Colors.transparent,
        appBar: AppBar(title: const Text('Kartu Saya')),
        body: siswa.isEmpty
            ? const ClayEmpty(
                icon: Icons.qr_code_2_rounded,
                title: 'Kartu belum tersedia',
                message:
                    'Kode kartu belum diterbitkan sekolah. Keluar lalu masuk '
                    'lagi setelah sekolah memperbarui sistemnya.',
              )
            : ListView(
                padding: const EdgeInsets.fromLTRB(
                  ClayTheme.sXl,
                  ClayTheme.sMd,
                  ClayTheme.sXl,
                  ClayTheme.sXxxl,
                ),
                children: [
                  Center(
                    child: SegmentedButton<bool>(
                      segments: const [
                        ButtonSegment(
                          value: true,
                          icon: Icon(Icons.qr_code_2_rounded),
                          label: Text('QR'),
                        ),
                        ButtonSegment(
                          value: false,
                          icon: Icon(Icons.view_week_rounded),
                          label: Text('Barcode'),
                        ),
                      ],
                      selected: {_qr},
                      onSelectionChanged: (v) => setState(() => _qr = v.first),
                    ),
                  ),
                  const SizedBox(height: ClayTheme.sLg),
                  for (final s in siswa) ...[
                    _Kartu(siswa: s, qr: _qr),
                    const SizedBox(height: ClayTheme.sLg),
                  ],
                  Text(
                    'Tunjukkan layar ini ke tablet absensi di sekolah (tab '
                    'Kartu). Naikkan kecerahan layar bila tidak terbaca. '
                    'Jangan bagikan tangkapan layar kartu ini: siapa pun yang '
                    'memegangnya bisa mengabsenkan Anda.',
                    style: TextStyle(fontSize: 12, color: ClayTheme.textMuted),
                    textAlign: TextAlign.center,
                  ),
                ],
              ),
      ),
    );
  }
}

class _Kartu extends StatelessWidget {
  const _Kartu({required this.siswa, required this.qr});

  final LinkedStudent siswa;
  final bool qr;

  @override
  Widget build(BuildContext context) {
    final kode = siswa.cardCode!;
    return ClaySurface(
      padding: EdgeInsets.zero,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(
              horizontal: ClayTheme.sXl,
              vertical: ClayTheme.sMd,
            ),
            decoration: const BoxDecoration(
              color: Color(0xFF1F3864),
              borderRadius: BorderRadius.vertical(
                top: Radius.circular(ClayTheme.rXl),
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'KARTU SISWA',
                  style: TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w800,
                    letterSpacing: .6,
                  ),
                ),
                Text(
                  siswa.schoolName,
                  style: const TextStyle(color: Colors.white70, fontSize: 12),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(ClayTheme.sXl),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  siswa.fullName,
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w800,
                    color: ClayTheme.textStrong,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  [
                    siswa.classroomName ?? '-',
                    if ((siswa.nis ?? '').isNotEmpty) 'NIS ${siswa.nis}',
                    if ((siswa.nisn ?? '').isNotEmpty) 'NISN ${siswa.nisn}',
                  ].join(' · '),
                  style: TextStyle(fontSize: 13, color: ClayTheme.textBody),
                ),
                const SizedBox(height: ClayTheme.sLg),
                // Latar putih tetap, juga di tema gelap: pemindai membutuhkan
                // garis hitam di atas dasar terang.
                Container(
                  color: Colors.white,
                  padding: const EdgeInsets.all(14),
                  alignment: Alignment.center,
                  child: qr
                      ? BarcodeWidget(
                          barcode: Barcode.qrCode(
                            errorCorrectLevel: BarcodeQRCorrectionLevel.medium,
                          ),
                          data: kode,
                          width: 220,
                          height: 220,
                          drawText: false,
                        )
                      : BarcodeWidget(
                          barcode: Barcode.code128(),
                          data: kode,
                          height: 90,
                          style: const TextStyle(
                            fontFamily: 'monospace',
                            fontSize: 14,
                            color: Colors.black,
                          ),
                        ),
                ),
                if (qr) ...[
                  const SizedBox(height: ClayTheme.sSm),
                  Center(
                    child: Text(
                      kode,
                      style: TextStyle(
                        fontFamily: 'monospace',
                        letterSpacing: 2,
                        color: ClayTheme.textBody,
                      ),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }
}
