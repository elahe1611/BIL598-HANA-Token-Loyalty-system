import matplotlib.pyplot as plt

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

summary.pivot(index="Transactions", columns="System", values="Execution_Time_s").plot(ax=axes[0,0], marker="o", logy=True, color=["#D97706", "#15803D"])

axes[0,0].set_title("Toplam Islem Suresi")
axes[0,0].set_xlabel("Islem Sayisi")
axes[0,0].set_ylabel("Sure (s)")

summary.pivot(index="Transactions", columns="System", values="Latency_ms").plot(ax=axes[0,1], marker="o", logy=True, color=["#D97706", "#15803D"])

axes[0,1].set_title("Ortalama Gecikme")
axes[0,1].set_xlabel("Islem Sayisi")
axes[0,1].set_ylabel("Gecikme (ms)")

summary.pivot(index="Transactions", columns="System", values="TPS").plot(ax=axes[1,0], marker="o", logy=True, color=["#D97706", "#15803D"])

axes[1,0].set_title("Islem Hizi")
axes[1,0].set_xlabel("Islem Sayisi")
axes[1,0].set_ylabel("TPS")

gas_data = summary[summary["System"] == "Blockchain"]

axes[1,1].bar(gas_data["Transactions"].astype(str), gas_data["Average_Gas"], color="#D97706")
axes[1,1].set_title("Ortalama Gas Tuketimi")
axes[1,1].set_xlabel("Islem Sayisi")
axes[1,1].set_ylabel("Gas / Islem")

fig.suptitle("HANA SELECT - Performans Analizi", fontsize=18)

plt.tight_layout()

plt.savefig("HANA_Performance_Analysis.png", dpi=300, bbox_inches="tight")

plt.show()

df.to_csv("HANA_Raw_Results.csv", index=False)

summary.to_csv("HANA_Summary_Results.csv", index=False)

print(summary.to_string(index=False))

