const $ = (s) => document.querySelector(s);
const list = $("#products");
const form = $("#form");

async function api(path, opts = {}) {
  const r = await fetch("/api" + path, {
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  const d = r.status === 204 ? null : await r.json();
  if (!r.ok) {
    throw Error(d?.error || r.statusText);
  }
  return d;
}

const esc = (s) =>
  String(s ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      })[c]
  );

async function refresh() {
  try {
    const rows = await api("/products");
    $("#status").textContent = `${rows.length} product(s)`;
    list.innerHTML = rows
      .map(
        (p) => `
      <article class="card">
        <h3>${esc(p.name)}</h3>
        <p>${esc(p.description)}</p>
        <div class="price">₹${Number(p.price).toFixed(2)}</div>
        <p>Quantity: ${p.quantity}</p>
        <button data-edit="${p.id}">Edit</button>
        <button class="delete" data-delete="${p.id}">Delete</button>
      </article>`
      )
      .join("");
  } catch (e) {
    $("#status").textContent = "Error: " + e.message;
  }
}

function reset() {
  form.reset();
  $("#id").value = "";
  $("#heading").textContent = "Add product";
  $("#save").textContent = "Add product";
  $("#cancel").hidden = true;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = $("#id").value;
  const p = {
    name: $("#name").value,
    description: $("#description").value,
    price: Number($("#price").value),
    quantity: Number($("#quantity").value),
  };

  try {
    await api(id ? "/products/" + id : "/products", {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(p),
    });
    reset();
    $("#message").textContent = "Saved";
    refresh();
  } catch (x) {
    $("#message").textContent = x.message;
  }
});

list.addEventListener("click", async (e) => {
  try {
    if (e.target.dataset.edit) {
      const p = await api("/products/" + e.target.dataset.edit);
      $("#id").value = p.id;
      $("#name").value = p.name;
      $("#description").value = p.description || "";
      $("#price").value = p.price;
      $("#quantity").value = p.quantity;
      $("#heading").textContent = "Edit product";
      $("#save").textContent = "Save changes";
      $("#cancel").hidden = false;
      scrollTo(0, 0);
    }

    if (e.target.dataset.delete && confirm("Delete this product?")) {
      await api("/products/" + e.target.dataset.delete, {
        method: "DELETE",
      });
      refresh();
    }
  } catch (x) {
    alert(x.message);
  }
});

$("#cancel").onclick = reset;
$("#refresh").onclick = refresh;

refresh();
