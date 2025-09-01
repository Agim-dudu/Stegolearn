function Intruksi() {
    Swal.fire({
        title: 'Instruksi Pengerjaan',
        icon: 'info',
        html: `
        <div class="text-left leading-relaxed">
            <ol class="list-decimal list-inside space-y-1">
                <li>Pastikan kamu telah membaca materi dengan baik sebelum mulai mengerjakan soal.</li>
                <li>Untuk melanjutkan ke materi berikutnya, kamu harus menjawab semua soal dengan benar.</li>
                <li>Baca soal dan perhatikan dengan baik perintah atau aturan (jika ada).</li>
                <li>Soal berikutnya akan terbuka hanya jika kamu telah menjawab soal-soal sebelumnya dengan benar.</li>
            </ol>
        </div>
        `,
        confirmButtonText: 'Saya Mengerti',
        confirmButtonColor: '#10b981' // emerald-500
    });
}