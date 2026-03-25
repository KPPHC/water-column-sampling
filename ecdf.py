import os
import matplotlib
matplotlib.use("Agg")

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# Function to compute and plot ECDF for any numeric column
def compute_ecdf(series):
    data = series.dropna().astype(float)
    x = np.sort(data)
    y = np.arange(1, len(x) + 1) / len(x)
    return x, y

def read_csv(data_dir, filename):
    path = os.path.join(data_dir, filename)

    if not os.path.exists(path):
        print(f"Skipping missing file: {path}")
        return None

    df = pd.read_csv(path)
    return df

def safe_stem(s: str) -> str:
    return s.replace("%", "pct")

def infer_condition(label: str) -> str:
    if "22" in label:
        return "room"
    if "12" in label:
        return "ice"
    if "32" in label:
        return "heat"
    if "ph+" in label:
        return "ph+"
    if "ph-" in label:
        return "ph-"
    if "turb" in label:
        return "turb"
    return "unknown"

def split_group_sources(filenames, label_map):
    fresh = []
    salt = []
    for fn in filenames:
        lab = label_map.get(fn, fn)
        if fn.startswith("fresh_") or lab.startswith("Fresh"):
            fresh.append((fn, lab))
        elif fn.startswith("salt_") or lab.startswith("Salt"):
            salt.append((fn, lab))
        else:
            # fallback: treat as "other"
            fresh.append((fn, lab))
    return fresh, salt


def plot_ecdf_sources(sources, column, outpath, title, xlabel=None, data_dir="data"):
    """
    sources: iterable of (filename, label)
    """

    MARKERS = {
    "Fresh": "o",
    "Salt": "s",
    }

    plt.figure(figsize=(6, 4))

    for filename, label in sources:
        df = read_csv(data_dir, filename)
        if df is None:
            continue
        if column not in df.columns:
            print(f"Skipping {filename}: column '{column}' not found")
            continue

        x, y = compute_ecdf(df[column])

        water = "Fresh" if label.startswith("Fresh") else "Salt" if label.startswith("Salt") else "Other"
        marker = MARKERS.get(water, ".")   # fallback
        linestyle = "-" if water == "Fresh" else "--"

        condition = infer_condition(label)
        color = CONDITION_COLORS.get(condition, "black")

        #plt.plot(x, y, marker, linestyle='none', label=label, markersize=4)
        #plt.step(x, y, where="post", label=label)
        #plt.plot(x, y, marker, linestyle="none", markersize=4)
        plt.step(x, y, where="post", color=color, linestyle=linestyle, linewidth=1.8, label=label)


    plt.xlabel(xlabel or column, fontsize=12)
    plt.ylabel("ECDF", fontsize=12)
    #plt.title(title)
    plt.grid(True)

    plt.legend(fontsize=10, 
                ncol=2,
                handletextpad=0.25,
                markerscale=1.65
                )

    os.makedirs(os.path.dirname(outpath) or ".", exist_ok=True)
    plt.savefig(outpath, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {outpath}")

def plot_ecdf_across_files(input_files, column, outdir, tag, xlabel=None, data_dir="data"):
    sources = list(input_files.items())  # (filename, label)
    safe_column = safe_stem(column)  # sanitize for filename
    outpath = os.path.join(outdir, f"{safe_column}_{tag}.png")
    title = f"ECDF comparison: {column}"
    plot_ecdf_sources(sources, column, outpath, title, xlabel=xlabel, data_dir=data_dir)


# def plot_group_fresh_vs_salt(column, group_name, modifiers, outdir, data_dir="data"):
#     sources = []
#     for mod in modifiers:
#         sources.append((f"fresh_{mod}.csv", f"Fresh ({mod})"))
#         sources.append((f"salt_{mod}.csv",  f"Salt ({mod})"))

#     outpath = os.path.join(outdir, f"{column}_fresh_vs_salt_{group_name}.png")
#     title = f"ECDF: fresh vs salt — {group_name} — {column}"
#     plot_ecdf_sources(sources, column, outpath, title, data_dir=data_dir)

def plot_group_fresh_vs_salt(column, group_name, filenames, outdir, label_map, xlabel=None, data_dir="data"):
    sources = [(fn, label_map.get(fn, fn)) for fn in filenames]  # fallback label=filename
    safe_column = safe_stem(column)  # sanitize for filename
    outpath = os.path.join(outdir, f"{safe_column}_fresh_vs_salt_{group_name}.png")
    title = f"{group_name} — {column}"
    plot_ecdf_sources(sources, column, outpath, title, xlabel=xlabel, data_dir=data_dir)


from matplotlib.lines import Line2D

def plot_ecdf_compare_two_columns(
        sources,
        col_a,
        col_b,
        outpath,
        label_a="Probe 1",
        label_b="Probe 2",
        xlabel=None,
        data_dir="data",
    ):
    plt.figure(figsize=(6, 4))

    LS_A = "-"    # Probe 1
    LS_B = "--"   # Probe 2
    LW = 1.8

    for filename, label in sources:
        df = read_csv(data_dir, filename)
        if df is None:
            continue

        missing = [c for c in (col_a, col_b) if c not in df.columns]
        if missing:
            print(f"Skipping {filename}: missing columns {missing}")
            continue

        condition = infer_condition(label)
        color = CONDITION_COLORS.get(condition, "black")

        x1, y1 = compute_ecdf(df[col_a])
        x2, y2 = compute_ecdf(df[col_b])

        # Give both lines labels so Matplotlib can build legend automatically
        plt.step(
            x1, y1, where="post",
            color=color, linestyle=LS_A, linewidth=LW,
            label=f"{label}",
        )
        plt.step(
            x2, y2, where="post",
            color=color, linestyle=LS_B, linewidth=LW,
            label=f"{label}",
        )

    plt.xlabel(xlabel or f"{col_a} vs {col_b}", fontsize=12)
    plt.ylabel("ECDF", fontsize=12)
    plt.grid(True)

    # Matplotlib decides order = plot order
    plt.legend(fontsize=9, ncol=2, columnspacing=1.2, handletextpad=0.6)
    handles, labels = plt.gca().get_legend_handles_labels()
    handles_even = handles[0::2]
    labels_even  = labels[0::2]

    handles_odd  = handles[1::2]
    labels_odd   = labels[1::2]

    handles = handles_even + handles_odd
    labels  = labels_even  + labels_odd

    from matplotlib.lines import Line2D

    # Split into two columns (since we arranged it as [all Probe1] + [all Probe2])
    n = len(handles)
    half = (n + 1) // 2  # safe for odd length (should be even in your case)

    h1, l1 = handles[:half], labels[:half]   # column 1 entries
    h2, l2 = handles[half:], labels[half:]   # column 2 entries

    # Invisible handle for text-only header
    header_handle = Line2D([], [], linestyle="None", linewidth=0)

    # Prepend headers to each column
    h1 = [header_handle] + h1
    l1 = [label_a] + l1

    h2 = [header_handle] + h2
    l2 = [label_b] + l2

    # Recombine columns back into a single list.
    # IMPORTANT: because legend fills row-wise, we concatenate col1 then col2.
    handles = h1 + h2
    labels  = l1 + l2

    plt.legend(
        handles,
        labels,
        ncol=2,
        fontsize=9,
        columnspacing=1.2,
        handletextpad=0.6,
    )


    os.makedirs(os.path.dirname(outpath) or ".", exist_ok=True)
    plt.savefig(outpath, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {outpath}")


def plot_compare_two_columns_for_group_split_water(
    col_a,
    col_b,
    group_name,
    filenames,
    outdir,
    label_map,
    xlabel=None,
    data_dir="data",
    label_a="Probe 1",
    label_b="Probe 2",
):
    fresh_sources, salt_sources = split_group_sources(filenames, label_map)

    # Fresh plot
    if fresh_sources:
        outpath_fresh = os.path.join(
            outdir,
            f"compare_{safe_stem(col_a)}_vs_{safe_stem(col_b)}_{group_name}_fresh.png"
        )
        plot_ecdf_compare_two_columns(
            sources=fresh_sources,
            col_a=col_a,
            col_b=col_b,
            outpath=outpath_fresh,
            label_a=label_a,
            label_b=label_b,
            xlabel=xlabel,
            data_dir=data_dir,
        )

    # Salt plot
    if salt_sources:
        outpath_salt = os.path.join(
            outdir,
            f"compare_{safe_stem(col_a)}_vs_{safe_stem(col_b)}_{group_name}_salt.png"
        )
        plot_ecdf_compare_two_columns(
            sources=salt_sources,
            col_a=col_a,
            col_b=col_b,
            outpath=outpath_salt,
            label_a=label_a,
            label_b=label_b,
            xlabel=xlabel,
            data_dir=data_dir,
        )





cols = {
    #"sample", #sample nr, not needed
    #"HE_*", #timestamped column, not needed
    "do.mg_raw_1A": "Dissolved oxygen (mg/L) Raw",
    "do.mg_avg_1A": "Dissolved oxygen (mg/L) Average",
    "do.%_raw_1B": "Dissolved oxygen (%) Raw",
    "do.%_avg_1B": "Dissolved oxygen (%) Average",
    "ec.ec_raw_2A": "Electrical conductivity (µS/cm) Raw",
    "ec.ec_avg_2A": "Electrical conductivity (µS/cm) Average",
    "ec.salinity_raw_2B": "Salinity (ppt) Raw",
    "ec.salinity_avg_2B": "Salinity (ppt) Average",
    "rtd.temp_raw_3A": "RTD Temperature (°C) Raw",
    "rtd.temp_avg_3A": "RTD Temperature (°C) Average",
    "keller.temp.celsius_raw_3B": "Keller Temperature (°C) Raw",
    "keller.temp.celsius_avg_3B": "Keller Temperature (°C) Average",
    "tds.temp_raw_3B": "TDS Temperature (°C) Raw",
    "ph_raw_4": "pH Raw",
    "ph_avg_4": "pH Average",
    "keller.pressure_raw_4": "Keller Pressure (kPa) Raw",
    "keller.pressure_avg_4": "Keller Pressure (kPa) Average",
    "tds.ec_raw_5": "TDS Electrical conductivity (µS/cm) Raw",
    "tds.ec_avg_5": "TDS Electrical conductivity (µS/cm) Average",
    "tds.ec.voltage_raw_5": "TDS Electrical conductivity voltage (V) Raw",
    "tds.ec.voltage_avg_5": "TDS Electrical conductivity voltage (V) Average",
    "keller.depth.m_raw_4": "Keller Depth (m) Raw",
    "tds.ec.ppm_raw_5": "TDS Electrical conductivity (ppm) Raw",
    "tds.ec.ppm_avg_5": "TDSElectrical conductivity (ppm) Average"
}



# Load CSV
fresh_input_files = {
    "fresh_room.csv": "Fresh (22ºC)",
    "fresh_ice.csv": "Fresh (12ºC)",
    "fresh_heat.csv": "Fresh (32C)",
    "fresh_soda.csv": "Fresh (ph+)",
    "fresh_vinegar.csv": "Fresh (ph-)",
    "fresh_coffee.csv": "Fresh (turb.)" 
}

salt_input_files = {
    "salt_room.csv": "Salt (22ºC)",
    "salt_ice.csv": "Salt (12ºC)",
    "salt_heat.csv": "Salt (32C)",
    "salt_soda.csv": "Salt (ph+)",
    "salt_vinegar.csv": "Salt (ph-)",
    "salt_coffee.csv": "Salt (turb.)"   
}

ALL_LABELS = {**fresh_input_files, **salt_input_files}

# GROUPS = {
#     "temp":   ["room", "ice", "heat"],
#     "ph":     ["room", "soda", "vinegar"],
#     "turb":   ["room", "coffee"],
# }

GROUPS = {
    "temp": [
        "fresh_room.csv",
        "fresh_ice.csv",
        "fresh_heat.csv",
        "salt_room.csv",
        "salt_ice.csv",
        "salt_heat.csv",
    ],
    "ph": [
        "fresh_room.csv",
        "fresh_soda.csv",
        "fresh_vinegar.csv",
        "salt_room.csv",
        "salt_soda.csv",
        "salt_vinegar.csv",
    ],
    "turb": [
        "fresh_room.csv",
        "fresh_coffee.csv",
        "salt_room.csv",
        "salt_coffee.csv",
    ],
}

CONDITION_COLORS = {
    "room":   "#1f77b4",  # blue
    "ice":    "#17becf",  # cyan
    "heat":   "#d62728",  # red
    "ph+":     "#6a0dad",  # purple
    "ph-":    "#f39c12",  # amber
    "turb":    "#8c564b", # brown
}

#df = pd.read_csv(f"data/{input_file}")

water_condition = "both" # or "salt"
if water_condition == "fresh":
    input_files = fresh_input_files
elif water_condition == "salt":
    input_files = salt_input_files
elif water_condition == "both":
    input_files = {**fresh_input_files, **salt_input_files}
else:
    raise ValueError(f"Unknown water condition: {water_condition}")



outdir = "plots"
os.makedirs(outdir, exist_ok=True)

# ---- switches ----
COMPARE_PROBES_EC = True          # probe2 vs probe5
PLOT_GROUP_FRESH_VS_SALT = False  # temp/ph/turb group figures for every column
PLOT_ACROSS_FILES = False         # fresh-only / salt-only / both for every column


if COMPARE_PROBES_EC:
    col_probe2 = "ec.ec_avg_2A"
    col_probe5 = "tds.ec_avg_5"

    comparison_probes = {
        "ec": {
            "col_a": "ec.ec_avg_2A",
            "col_b": "tds.ec_avg_5",
            "label_a": "Probe 2 (ec.ec)",
            "label_b": "Probe 5 (tds.ec)",
            "xlabel": "Electrical conductivity (µS/cm)",
        },
    } 

    # Compare across groups (temp/ph/turb) using your existing GROUPS + labels
    for key, cfg in comparison_probes.items():
        for group_name, filenames in GROUPS.items():
            plot_compare_two_columns_for_group_split_water(
                col_a=cfg["col_a"],
                col_b=cfg["col_b"],
                group_name=group_name,
                filenames=filenames,
                outdir=outdir,
                label_map=ALL_LABELS,
                xlabel=cfg["xlabel"],
                data_dir="data",
                label_a=cfg["label_a"],
                label_b=cfg["label_b"],
            )

if PLOT_GROUP_FRESH_VS_SALT:
    for col, xlabel in cols.items():
        for group_name, filenames in GROUPS.items():
            plot_group_fresh_vs_salt(
                column=col,
                group_name=group_name,
                filenames=filenames,
                outdir=outdir,
                label_map=ALL_LABELS,
                xlabel=xlabel
            )
    
if PLOT_ACROSS_FILES:
    for col, xlabel in cols.items():
        plot_ecdf_across_files(
            input_files=input_files,
            column=col,
            outdir=outdir,
            tag=water_condition,
            xlabel=xlabel
        )



#for col in cols:
   #plot_ecdf(df, "do.mg_raw_1A", outdir)
