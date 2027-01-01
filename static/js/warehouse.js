"use strict";

// All requests go to the actual Flask server.

const $ = (id) => document.getElementById(id);

const catalog = JSON.parse(
    $("catalog-data").textContent
);

const roleNames = {
    DEPT_X: "Warehouse",
    DEPT_Y: "Production",
    DEPT_W: "Finance",
    ADMIN: "Administrator"
};

const departments = {
    DEPT_X: "X",
    DEPT_Y: "Y",
    DEPT_W: "W",
    ADMIN: "ALL"
};

const pageNames = {
    overview: "Overview",
    requests: "Stock requests",
    "create-request": "Create request",
    receive: "Receive batch",
    scan: "Scan serial",
    summary: "Stock summary",
    users: "Users"
};

const access = {
    overview: ["DEPT_X", "DEPT_Y", "DEPT_W", "ADMIN"],
    requests: ["DEPT_X", "DEPT_Y", "DEPT_W", "ADMIN"],
    "create-request": ["DEPT_W", "ADMIN"],
    receive: ["DEPT_X", "ADMIN"],
    scan: ["DEPT_X", "ADMIN"],
    summary: ["ADMIN"],
    users: ["ADMIN"]
};

const state = {
    token: null,
    user: null,
    page: "overview",
    requests: []
};

const tokenKey = "warehouse.session";


// ---------- 1. Session management ----------

function readToken() {
    try {
        return sessionStorage.getItem(tokenKey);
    } catch {
        return null;
    }
}

function saveToken(token) {
    state.token = token;

    try {
        if (token) {
            sessionStorage.setItem(tokenKey, token);
        } else {
            sessionStorage.removeItem(tokenKey);
        }
    } catch {
        // Memory-only session if browser storage is unavailable.
    }
}

function allowed(page) {
    return access[page]?.includes(state.user?.role) ?? false;
}

function canAct(role) {
    return state.user?.role === role ||
           state.user?.role === "ADMIN";
}


// ---------- 2. Display messages ----------

function message(element, text = "", kind = "") {
    element.textContent = text;

    element.classList.remove("error", "success");

    if (kind) {
        element.classList.add(kind);
    }

    if (element.id === "global-message") {
        element.hidden = !text;
    }
}

function formMessage(form, text, kind) {
    message(form.querySelector(".feedback"), text, kind);
}

function globalMessage(text, kind) {
    message($("global-message"), text, kind);
}


// ---------- 3. Login view ----------

function showLogin(text = "", kind = "") {
    saveToken(null);

    state.user = null;
    state.requests = [];

    $("app-view").hidden = true;
    $("login-view").hidden = false;

    $("login-form").reset();

    for (const id of [
        "request-form",
        "batch-form",
        "scan-form",
        "user-form"
    ]) {
        const form = $(id);

        form.reset();

        formMessage(form, "");
    }

    initCatalogForms();

    $("serial-count").textContent = "0 units";

    $("scan-result").replaceChildren();
    $("scan-result").hidden = true;

    $("request-filter").value = "";

    globalMessage("");

    message($("login-message"), text, kind);

    $("login-form").elements.username.focus();
}


// ---------- 4. API connection ----------

async function api(
    path,
    {
        method = "GET",
        body,
        authenticated = true
    } = {}
) {
    const token = state.token;

    const headers = {
        Accept: "application/json"
    };

    if (authenticated && token) {
        headers.Authorization = "Bearer " + token;
    }

    if (body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    let response;

    try {
        response = await fetch(path, {
            method,
            headers,
            body: body === undefined
                ? undefined
                : JSON.stringify(body),
            cache: "no-store"
        });

    } catch {
        throw new Error(
            "Cannot reach the Flask server. Make sure app.py is running."
        );
    }

    // Ignore results belonging to a session that has ended.

    if (authenticated && token !== state.token) {
        throw new Error("Session changed.");
    }

    let data;

    try {
        data = await response.json();

    } catch {
        throw new Error(
            "The server returned an unexpected response (HTTP " +
            response.status + ")."
        );
    }

    if (!response.ok) {

        if (response.status === 401 && authenticated) {
            showLogin(
                "Session ended. Please sign in again.",
                "error"
            );
        }

        throw new Error(
            typeof data.error === "string"
                ? data.error
                : "HTTP " + response.status
        );
    }

    return data;
}


// ---------- 5. Form and button helpers ----------

async function busy(button, action) {
    if (button.disabled) return;

    button.disabled = true;

    try {
        await action();

    } finally {
        button.disabled = false;
    }
}

function bindForm(id, handler) {
    const form = $(id);

    form.addEventListener("submit", (event) => {

        event.preventDefault();

        const button = form.querySelector(
            'button[type="submit"]'
        );

        const values = Object.fromEntries(
            new FormData(form)
        );

        busy(button, async () => {

            formMessage(form, "");

            try {
                await handler(values, form);

            } catch (error) {
                formMessage(
                    form,
                    error.message,
                    "error"
                );
            }
        });
    });
}

function bindRefresh(id, action) {
    const button = $(id);

    button.addEventListener("click", () =>

        busy(button, async () => {

            globalMessage("");

            try {
                await action();

            } catch (error) {

                if (state.user) {
                    globalMessage(error.message, "error");
                }
            }
        })
    );
}


// ---------- 6. Client and product catalog ----------

function fillSelect(select, entries, placeholder) {
    select.replaceChildren(
        new Option(placeholder, "")
    );

    for (const [value, label] of entries) {
        select.add(new Option(label, value));
    }
}

function initCatalogForms() {

    for (const form of [
        $("request-form"),
        $("batch-form")
    ]) {

        const client = form.elements.client_id;
        const product = form.elements.product_id;
        const model = form.elements.model;

        fillSelect(
            client,
            Object.entries(catalog).map(
                ([id, item]) => [id, item.name || id]
            ),
            "Choose client"
        );

        const updateModel = () => {

            const list =
                catalog[client.value]
                ?.products?.[product.value]
                ?.models || [];

            fillSelect(
                model,
                list.map((name) => [name, name]),
                "Choose model"
            );

            model.disabled = !product.value;
        };

        const updateProduct = () => {

            const products =
                catalog[client.value]?.products || {};

            fillSelect(
                product,
                Object.entries(products).map(
                    ([id, item]) => [id, item.name || id]
                ),
                "Choose product"
            );

            product.disabled = !client.value;

            updateModel();
        };

        client.onchange = updateProduct;
        product.onchange = updateModel;

        updateProduct();
    }
}

function clientName(id) {
    return catalog[id]?.name || id;
}

function productName(client, product) {
    return catalog[client]?.products?.[product]?.name || product;
}


// ---------- 7. Table and display helpers ----------

function cell(row, value) {
    const td = document.createElement("td");

    td.textContent = value ?? "—";

    row.append(td);

    return td;
}

function rowFor(body) {
    const row = document.createElement("tr");

    body.append(row);

    return row;
}

function emptyRows(body, columns, text) {
    const td = cell(rowFor(body), text);

    td.colSpan = columns;
    td.className = "empty";
}

function small(parent, text) {
    const span = document.createElement("span");

    span.className = "small";
    span.textContent = text;

    parent.append(span);
}

function statusBadge(value) {
    const badge = document.createElement("span");

    badge.className = "status " + (
        typeof value === "string" &&
        /^[A-Z_]+$/.test(value)
            ? value.toLowerCase()
            : ""
    );

    badge.textContent = value ?? "—";

    return badge;
}

function statusCell(row, value) {
    const td = cell(row, "");

    td.append(statusBadge(value));

    return td;
}

function dateLabel(value) {
    if (!value) return "—";

    const dt = new Date(value);

    return Number.isNaN(dt.getTime())
        ? String(value)
        : dt.toLocaleString(undefined, {
            dateStyle: "short",
            timeStyle: "short"
        });
}

function idCell(row, id) {
    const td = cell(row, String(id).slice(0, 8));

    td.title = String(id);

    return td;
}


// ---------- 8. Retrieve stock requests ----------

async function refreshRequests() {
    const result = await api("/api/requests");

    state.requests = result.requests;

    renderOverview();
    renderRequests();
}


// ---------- 9. Dashboard overview ----------

function renderOverview() {

    const stats = $("overview-stats");

    stats.replaceChildren();

    const statuses = [
        "PENDING",
        "APPROVED",
        "COMPLETED",
        "REJECTED"
    ];

    const values = [
        ["Visible requests", state.requests.length],

        ...statuses.map(s => [
            s[0] + s.slice(1).toLowerCase(),
            state.requests.filter(
                r => r.status === s
            ).length
        ])
    ];

    for (const [label, count] of values) {

        const card = document.createElement("div");

        card.className = "stat";

        const name = document.createElement("small");

        name.textContent = label;

        const n = document.createElement("strong");

        n.textContent = count;

        card.append(name, n);
        stats.append(card);
    }

    const body = $("recent-rows");

    body.replaceChildren();

    for (const request of state.requests.slice(0, 5)) {

        const row = rowFor(body);

        idCell(row, request.id);

        cell(
            row,
            productName(
                request.client_id,
                request.product_id
            )
        );

        cell(row, request.quantity);

        statusCell(row, request.status);
    }

    if (!body.children.length) {
        emptyRows(body, 4, "No requests to display.");
    }
}


// ---------- 10. Stock request list ----------

function renderRequests() {

    const body = $("request-rows");

    body.replaceChildren();

    const filter = $("request-filter").value;

    const records = state.requests.filter(
        r => !filter || r.status === filter
    );

    for (const request of records) {

        const row = rowFor(body);

        idCell(row, request.id);

        const product = cell(
            row,
            clientName(request.client_id)
        );

        small(
            product,
            productName(
                request.client_id,
                request.product_id
            )
        );

        cell(row, request.model);
        cell(row, request.quantity);

        const status = statusCell(row, request.status);

        if (request.rejection_reason) {
            small(status, request.rejection_reason);
        }

        cell(row, dateLabel(request.updated_at));

        const action = cell(row, "");

        const operation =
            request.status === "PENDING" &&
            canAct("DEPT_Y")
                ? "approve"
                : request.status === "APPROVED" &&
                  canAct("DEPT_X")
                    ? "complete"
                    : null;

        if (!operation) {

            action.textContent = "—";

            continue;
        }

        const button = document.createElement("button");

        button.className = "primary";

        button.textContent =
            operation === "approve"
                ? "Approve"
                : "Complete";

        button.addEventListener("click", () =>

            busy(button, async () => {

                if (!window.confirm(
                    operation === "approve"
                        ? "Approve this stock request?"
                        : "Process this request and allocate available stock?"
                )) {
                    return;
                }

                globalMessage("");

                try {

                    const result = await api(
                        "/api/requests/" +
                        encodeURIComponent(request.id) +
                        "/" + operation,
                        { method: "PATCH" }
                    );

                    const updated = result.request;

                    const rejected =
                        updated.status === "REJECTED";

                    globalMessage(
                        rejected
                            ? "Request rejected: " +
                              (
                                  updated.rejection_reason ||
                                  "Insufficient stock"
                              )
                            : result.message,

                        rejected ? "error" : "success"
                    );

                    // Retain the update even if refresh fails.

                    state.requests = state.requests.map(
                        r => r.id === updated.id
                            ? updated
                            : r
                    );

                    renderRequests();

                    await refreshRequests();

                } catch (error) {

                    if (state.user) {
                        globalMessage(
                            error.message,
                            "error"
                        );
                    }
                }
            })
        );

        action.append(button);
    }

    if (!body.children.length) {
        emptyRows(
            body,
            7,
            "No requests match this view."
        );
    }
}


// ---------- 11. Stock summary ----------

async function loadSummary() {

    const body = $("summary-rows");

    const data = await api("/api/stock/summary");

    body.replaceChildren();

    for (const item of data.summary) {

        const row = rowFor(body);

        cell(row, clientName(item.client_id));

        cell(
            row,
            productName(
                item.client_id,
                item.product_id
            )
        );

        cell(row, item.model);

        cell(row, item.available_count);
    }

    if (!body.children.length) {
        emptyRows(body, 4, "No inventory records.");
    }
}


// ---------- 12. List users ----------

async function loadUsers() {

    const body = $("user-rows");

    const data = await api("/api/users");

    body.replaceChildren();

    for (const user of data.users) {

        const row = rowFor(body);

        cell(row, user.full_name);
        cell(row, user.username);

        cell(
            row,
            roleNames[user.role] || user.role
        );

        cell(row, user.department);

        cell(row, dateLabel(user.created_at));
    }

    if (!body.children.length) {
        emptyRows(body, 5, "No registered users.");
    }
}


// ---------- 13. Navigation ----------

async function openPage(page) {

    if (!allowed(page)) return;

    state.page = page;

    globalMessage("");

    $("page-title").textContent = pageNames[page];

    for (const section of document.querySelectorAll(
        "[data-section]"
    )) {
        section.hidden = section.dataset.section !== page;
    }

    for (const button of document.querySelectorAll(
        "[data-page]"
    )) {

        const active = button.dataset.page === page;

        button.classList.toggle("active", active);

        if (active) {
            button.setAttribute("aria-current", "page");
        } else {
            button.removeAttribute("aria-current");
        }
    }

    try {

        if (page === "overview" ||
            page === "requests") {

            await refreshRequests();
        }

        if (page === "summary") {
            await loadSummary();
        }

        if (page === "users") {
            await loadUsers();
        }

    } catch (error) {

        if (state.user) {
            globalMessage(error.message, "error");
        }
    }
}


// ---------- 14. Display authenticated dashboard ----------

async function showApp(user) {

    state.user = user;
    state.requests = [];

    $("login-view").hidden = true;
    $("app-view").hidden = false;

    const role = roleNames[user.role] || user.role;

    $("role-label").textContent = role;

    $("sidebar-role").textContent =
        role + " · " + user.department;

    $("profile-name").textContent = user.full_name;

    $("profile-username").textContent = user.username;

    $("avatar").textContent = user.full_name
        .split(/\s+/)
        .filter(Boolean)
        .slice(0, 2)
        .map(s => s[0])
        .join("")
        .toUpperCase();

    $("welcome-heading").textContent =
        "Welcome, " + user.full_name;

    for (const el of document.querySelectorAll(
        "[data-page], [data-open]"
    )) {

        el.hidden = !allowed(
            el.dataset.page || el.dataset.open
        );
    }

    for (const id of [
        "recent-rows",
        "request-rows",
        "summary-rows",
        "user-rows",
        "overview-stats"
    ]) {

        $(id).replaceChildren();
    }

    await openPage("overview");
}


// ---------- 15. Login ----------

$("login-form").addEventListener("submit", event => {

    event.preventDefault();

    const form = event.currentTarget;

    const values = Object.fromEntries(
        new FormData(form)
    );

    busy(form.querySelector("button"), async () => {

        message($("login-message"));

        try {

            const result = await api(
                "/api/login",
                {
                    method: "POST",
                    authenticated: false,
                    body: {
                        username: values.username.trim(),
                        password: values.password
                    }
                }
            );

            saveToken(result.token);

            const user = await api("/api/me");

            form.reset();

            await showApp(user);

        } catch (error) {

            saveToken(null);

            message(
                $("login-message"),
                error.message,
                "error"
            );
        }
    });
});


// ---------- 16. Logout ----------

$("logout").addEventListener("click", () =>

    busy($("logout"), async () => {

        try {

            await api(
                "/api/logout",
                { method: "POST" }
            );

            showLogin("Signed out.", "success");

        } catch (error) {

            if (state.user) {

                globalMessage(
                    "Sign out failed: " +
                    error.message +
                    " Please retry.",
                    "error"
                );
            }
        }
    })
);


// ---------- 17. Navigation events ----------

for (const button of document.querySelectorAll(
    "[data-page], [data-open]"
)) {

    button.addEventListener("click", () =>

        openPage(
            button.dataset.page ||
            button.dataset.open
        )
    );
}

$("request-filter").addEventListener(
    "change",
    renderRequests
);

bindRefresh("refresh-overview", refreshRequests);

bindRefresh("refresh-requests", refreshRequests);

bindRefresh("refresh-summary", loadSummary);

bindRefresh("refresh-users", loadUsers);


// ---------- 18. Create a stock request ----------

bindForm("request-form", async (values, form) => {

    const quantity = Number(values.quantity);

    if (!Number.isInteger(quantity) || quantity < 1) {

        throw new Error(
            "Quantity must be a positive integer."
        );
    }

    const result = await api(
        "/api/requests",
        {
            method: "POST",
            body: {
                client_id: values.client_id,
                product_id: values.product_id,
                model: values.model,
                quantity
            }
        }
    );

    form.elements.quantity.value = "";

    formMessage(
        form,
        result.message +
        " · Request " +
        result.request.id.slice(0, 8),
        "success"
    );
});


// ---------- 19. Receive batch ----------

function serialList(value) {

    return value
        .split(/\r?\n/)
        .map(s => s.trim())
        .filter(Boolean);
}

$("batch-form").elements.serials.addEventListener(
    "input",
    event => {

        $("serial-count").textContent =
            serialList(event.target.value).length +
            " units";
    }
);

bindForm("batch-form", async (values, form) => {

    const serials = serialList(values.serials);

    if (!serials.length) {

        throw new Error(
            "Enter at least one serial number."
        );
    }

    const result = await api(
        "/api/batches",
        {
            method: "POST",
            body: {
                barcode: values.barcode.trim(),
                client_id: values.client_id,
                product_id: values.product_id,
                model: values.model,
                scanned_serials: serials
            }
        }
    );

    form.elements.barcode.value = "";
    form.elements.serials.value = "";

    $("serial-count").textContent = "0 units";

    formMessage(
        form,
        result.message +
        " · " +
        result.batch.quantity +
        " units received",
        "success"
    );
});


// ---------- 20. Scan serial ----------

bindForm("scan-form", async (values, form) => {

    const panel = $("scan-result");

    panel.hidden = true;

    panel.replaceChildren();

    const serial = values.serial.trim();

    if (!serial) {

        throw new Error("Enter a serial number.");
    }

    const { serial: record } = await api(
        "/api/serials/" + encodeURIComponent(serial)
    );

    for (const [label, value] of [
        ["Serial number", record.serial],
        ["Client", record.client],
        ["Product", record.product],
        ["Model", record.model],
        ["Status", record.status]
    ]) {

        const dt = document.createElement("dt");

        dt.textContent = label;

        const dd = document.createElement("dd");

        if (label === "Status") {

            dd.append(statusBadge(value));

        } else {

            dd.textContent = value;
        }

        panel.append(dt, dd);
    }

    panel.hidden = false;

    formMessage(
        form,
        "Serial found.",
        "success"
    );
});


// ---------- 21. Create user ----------

$("user-form").elements.role.addEventListener(
    "change",
    event => {

        $("user-form").elements.department.value =
            departments[event.target.value];
    }
);

bindForm("user-form", async (values, form) => {

    const result = await api(
        "/api/users",
        {
            method: "POST",
            body: {
                username: values.username.trim(),
                password: values.password,
                role: values.role,
                department: values.department,
                full_name: values.full_name.trim()
            }
        }
    );

    form.reset();

    form.elements.department.value =
        departments[form.elements.role.value];

    formMessage(
        form,
        result.message +
        " · " +
        result.user.username,
        "success"
    );

    try {

        await loadUsers();

    } catch (error) {

        if (state.user) {

            globalMessage(
                "User created; list refresh failed: " +
                error.message,
                "error"
            );
        }
    }
});


// ---------- 22. Initialize application ----------

initCatalogForms();


// Restore an existing session only after Flask validates it.

(async () => {

    const token = readToken();

    if (!token) return;

    saveToken(token);

    try {

        await showApp(
            await api("/api/me")
        );

    } catch (error) {

        showLogin(error.message, "error");
    }
})();