import streamlit as st
import time
import random
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Laplace Determinant Calculator",
    layout="wide"
)

# Recursive Laplace algorithm

def determinant(matrix):
    global calls

    calls += 1

    if calls % 20000 == 0:
        update_progress()

    n = len(matrix)

    if n == 1:
        return matrix[0][0]

    result = 0

    for j in range(n):
        minor = []

        for row in matrix[1:]:
            minor.append(row[:j] + row[j+1:])

        result += (-1)**j * matrix[0][j] * determinant(minor)

    return result


# Calculate total recursive calls

def total_calls(n):
    if n == 1:
        return 1

    return 1 + n * total_calls(n - 1)


# Update progress bar

def update_progress():

    elapsed = time.perf_counter() - start_time

    percent = calls / expected_calls

    remaining = (elapsed / calls) * (expected_calls - calls)

    progress.progress(min(percent, 1.0))

    status.text(
        f"Matrix: {current_n} x {current_n} | "
        f"Progress: {percent * 100:.2f}% | "
        f"Elapsed: {elapsed:.2f}s | "
        f"Remaining: {remaining:.2f}s | "
        f"Calls: {calls:,}"
    )


# Generate random matrix

def generate_matrix(n):

    matrix = []

    for i in range(n):
        row = []

        for j in range(n):
            row.append(random.randint(1, 9))

        matrix.append(row)

    return matrix


# User interface

st.title("Laplace Determinant Calculator")

st.caption("Recursive Algorithm and Time Complexity Analysis")

size = st.selectbox(
    "Select Matrix Size",
    range(3, 11)
)

if "matrix_size" not in st.session_state or st.session_state.matrix_size != size:

    st.session_state.matrix_size = size
    st.session_state.matrix = generate_matrix(size)

if st.button("Generate New Matrix"):

    st.session_state.matrix = generate_matrix(size)

st.subheader("Input Matrix")

matrix = st.data_editor(
    pd.DataFrame(st.session_state.matrix),
    key=f"matrix_{size}"
)

# Calculate button

calculate = st.button("Calculate", type="primary")

progress = st.progress(0)

status = st.empty()

# Start calculations

if calculate:

    calls = 0

    expected_calls = sum(
        total_calls(n) for n in range(3, size + 1)
    )

    history_n = []
    history_time = []
    results = []

    start_time = time.perf_counter()

    for n in range(3, size + 1):

        current_n = n

        if n == size:
            current_matrix = matrix.values.tolist()
        else:
            current_matrix = generate_matrix(n)

        previous_calls = calls

        matrix_start = time.perf_counter()

        answer = determinant(current_matrix)

        elapsed_time = time.perf_counter() - matrix_start

        history_n.append(n)
        history_time.append(elapsed_time)

        results.append({
            "Matrix Size": n,
            "Determinant": answer,
            "Function Calls": calls - previous_calls,
            "Time (seconds)": elapsed_time
        })

        update_progress()

    progress.progress(100)

    total_time = time.perf_counter() - start_time

    status.success("Calculation Completed")

    # Summary

    col1, col2, col3 = st.columns(3)

    col1.metric("Determinant", str(answer))
    col2.metric("Total Calls", f"{calls:,}")
    col3.metric("Total Time", f"{total_time:.4f} s")

    # Results table

    st.subheader("Calculation Results")

    st.dataframe(pd.DataFrame(results))

    # Execution time chart

    st.subheader("Execution Time Chart")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(history_n, history_time, marker="o")

    ax.set_xlabel("Matrix Size")
    ax.set_ylabel("Execution Time (seconds)")
    ax.set_title("Laplace Time Complexity")
    ax.set_xticks(history_n)
    ax.grid(True)

    st.pyplot(fig)

    plt.close(fig)
