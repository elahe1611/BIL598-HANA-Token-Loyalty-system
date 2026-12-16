# BIL598 – HANA SELECT sadakat prototipi
Elahe Eskandarzadeh | Konu 8

## Amaç
Tek mağazalı token ödül sistemi: EthereumTester/Py-EVM ve bellek içi SQLite karşılaştırması. Gerçek kişisel veri, kripto para veya canlı ağ kullanılmaz. TokenLink işlevlerinden ve Aran vd. merkezi baseline yaklaşımından uyarlanmıştır; tam reproduction değildir.

## Çalıştırma
- Google Colab'da HANA_Token_Loyalty_System.ipynb dosyasını açın.
- İlk hücrede bağımlılıkları kurun ve hücreleri sırayla çalıştırın. İlk çalıştırmada Solidity derleyicisi 0.8.24 indirilir (internet gerekir).
- Alternatif olarak Python 3.13 ortamında `python -m pip install -r requirements.txt` ve `python run_experiment.py` komutlarını kullanabilirsiniz. Alternatif script, notebook hücrelerinden çıkarılmıştır; bu paketleme sonrasında ayrı bir ortamda yeniden çalıştırılmamıştır.
- setup.py, functional_tests.py, benchmark.py ve analysis.py notebook bölümlerinin ayrı kaynak kopyalarıdır; ortak değişkenleri kullanırlar, tek başlarına çalıştırılmak üzere tasarlanmamıştır.
- Gaz tüketimi deployment için 730482; adres notebook çıktısında bulunur. Yeni ortamda süreler ve adres değişebilir.
- parameters.json deneyde kullanılan parametrelerin kaydıdır; script bu dosyayı dinamik olarak okumaz.
- Beş işlemlik sentetik iş yükü benchmark.py içinde üretilir; gerçek müşteri dosyası yoktur.
- HANA_Raw_Results.csv ve HANA_Summary_Results.csv orijinal Colab deneyinden alınmıştır. PNG sonuçlar ve mimari çizim dahildir.
- Python 3.13, Solidity 0.8.24, web3 7.16.0, eth-tester 0.13.0b1, py-evm 0.12.1b1 ve py-solc-x 2.1.0 kullanılmıştır. pandas ve matplotlib'in ilk oturumdaki kesin sürümleri kaydedilmemiştir.
- Akıllı sözleşme SPDX MIT etiketi taşır; bağımlılıklar kendi lisanslarına tabidir. Kod ChatGPT desteğiyle bu proje için oluşturuldu, öğrenci Colab'da çalıştırdı ve çıktıları kaydetti. Kaynak makaleler raporda belgelenmiştir.

## Sınırlılıklar
Sıralı test, bellek içi SQLite, tek süreçli EVM; gerçek ağ, gerçek ücret, paralel iş yükü veya üretim güvenliği ölçülmemiştir. 
