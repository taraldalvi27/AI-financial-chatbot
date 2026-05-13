import matplotlib.pyplot as plt


def plot_comparison(df, x_attr, y_attr):

    # CASE 1 → Small number of companies → Scatter Plot
    if len(df) <= 5:

        fig, ax = plt.subplots(figsize=(7, 5))

        ax.scatter(df[x_attr], df[y_attr])

        # label points
        for i in range(len(df)):
            ax.annotate(
                df["Name"].iloc[i],
                (df[x_attr].iloc[i], df[y_attr].iloc[i])
            )

        ax.set_xlabel(x_attr)
        ax.set_ylabel(y_attr)
        ax.set_title(f"{x_attr} vs {y_attr} (Scatter Plot)")

        return fig

    # CASE 2 → Large number of companies → Horizontal Bar Chart
    else:

        fig, ax = plt.subplots(figsize=(10, 6))

        df_sorted = df.sort_values(by=x_attr, ascending=True)

        bar_width = 0.4
        y_positions = range(len(df_sorted))

        ax.barh(
            [y - bar_width / 2 for y in y_positions],
            df_sorted[x_attr],
            height=bar_width,
            label=x_attr
        )

        ax.barh(
            [y + bar_width / 2 for y in y_positions],
            df_sorted[y_attr],
            height=bar_width,
            label=y_attr
        )

        ax.set_yticks(list(y_positions))
        ax.set_yticklabels(df_sorted["Name"])

        ax.set_xlabel("Values")
        ax.set_title(f"{x_attr} vs {y_attr} (Bar Comparison)")
        ax.legend()

        return fig
    
def plot_company_comparison(df, x_attr, y_attr):

    fig, ax = plt.subplots(figsize=(8, 5))

    x = range(len(df))
    bar_width = 0.35

    ax.bar(
        [i - bar_width / 2 for i in x],
        df[x_attr],
        width=bar_width,
        label=x_attr
    )

    ax.bar(
        [i + bar_width / 2 for i in x],
        df[y_attr],
        width=bar_width,
        label=y_attr
    )

    ax.set_xticks(list(x))
    ax.set_xticklabels(df["Name"], rotation=15)

    ax.set_ylabel("Values")
    ax.set_title(f"{x_attr} vs {y_attr} (Company Comparison)")
    ax.legend()

    return fig