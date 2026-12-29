/* TASEMS staff screens: sidebar, branch picker and dropdowns. Every page works without this file;
   it only adds comfort (collapse, search, closing menus). No framework, no outside services. */
(function () {
  "use strict";
  var root = document.documentElement;
  var wide = window.matchMedia("(min-width: 64rem)");

  // ---------- Sidebar: collapse on wide screens (remembered), slide in on phones ----------
  var toggle = document.getElementById("sidebar-toggle");
  function remember(value) {
    try { localStorage.setItem("tasems.sidebar", value); } catch (e) { /* private mode: not remembered */ }
  }
  function syncExpanded() {
    if (!toggle) return;
    var open = wide.matches ? !root.classList.contains("sidebar-collapsed") : root.classList.contains("sidebar-open");
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  }
  if (toggle) {
    toggle.addEventListener("click", function () {
      if (wide.matches) {
        var collapsed = root.classList.toggle("sidebar-collapsed");
        remember(collapsed ? "collapsed" : "open");
      } else {
        root.classList.toggle("sidebar-open");
      }
      syncExpanded();
    });
    wide.addEventListener("change", function () { root.classList.remove("sidebar-open"); syncExpanded(); });
    syncExpanded();
  }
  document.querySelectorAll("[data-close-sidebar]").forEach(function (el) {
    el.addEventListener("click", function () { root.classList.remove("sidebar-open"); syncExpanded(); });
  });

  // ---------- Dropdowns (<details data-dropdown>): close on outside click and Escape ----------
  var dropdowns = document.querySelectorAll("details[data-dropdown]");
  document.addEventListener("click", function (event) {
    dropdowns.forEach(function (d) { if (d.open && !d.contains(event.target)) d.open = false; });
  });
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    dropdowns.forEach(function (d) {
      if (d.open) { d.open = false; d.querySelector("summary").focus(); }
    });
    if (root.classList.contains("sidebar-open")) { root.classList.remove("sidebar-open"); syncExpanded(); }
  });

  // ---------- Confirm before risky actions: <form data-confirm="…"> ----------
  // The page stays usable without JavaScript (the form simply submits). With it, a dialog asks first;
  // the form is then sent with the same button that was pressed, so its name/value is kept.
  var dialog = document.getElementById("confirm-dialog");
  document.addEventListener("submit", function (event) {
    var form = event.target;
    var submitter = event.submitter || null;
    // a button may ask its own question (R65: "Save and empty those boxes"), else the form's
    var asker = submitter && submitter.hasAttribute("data-confirm") ? submitter : form.matches("form[data-confirm]") ? form : null;
    if (!asker || form.dataset.confirmed === "1") return;
    event.preventDefault();
    var question = asker.getAttribute("data-confirm");
    if (!dialog || typeof dialog.showModal !== "function") {
      if (window.confirm(question)) { form.dataset.confirmed = "1"; send(form, submitter); }
      return;
    }
    dialog.querySelector("[data-dialog-text]").textContent = question;
    var ok = dialog.querySelector("[data-dialog-ok]");
    ok.textContent = asker.getAttribute("data-confirm-button") || ok.dataset.defaultLabel;
    dialog.returnValue = "";
    dialog.onclose = function () {
      if (dialog.returnValue === "ok") { form.dataset.confirmed = "1"; send(form, submitter); }
    };
    dialog.showModal();
  });
  function send(form, submitter) {
    if (typeof form.requestSubmit === "function") form.requestSubmit(submitter || undefined);
    else form.submit();
  }

  // ---------- Stop double submissions (e.g. a payment saved twice) ----------
  document.addEventListener("submit", function (event) {
    var form = event.target;
    // Read attributes, not form.method/form.target: a field named "method" (e.g. payment method) hides them.
    var method = (form.getAttribute("method") || "get").toLowerCase();
    if (event.defaultPrevented || method !== "post" || form.getAttribute("target") === "_blank") return;
    if (form.dataset.sending === "1") { event.preventDefault(); return; }
    form.dataset.sending = "1";
    var button = event.submitter;
    if (button && button.classList.contains("button")) button.setAttribute("aria-busy", "true");
    // If the answer is a download (no new page), make the form usable again.
    setTimeout(function () { reset(form); }, 8000);
  });
  function reset(form) {
    delete form.dataset.sending;
    delete form.dataset.confirmed;
    form.querySelectorAll('[aria-busy="true"]').forEach(function (b) { b.removeAttribute("aria-busy"); });
  }
  // Coming back with the browser's Back button shows the page from memory: clear busy states.
  window.addEventListener("pageshow", function (event) {
    if (event.persisted) document.querySelectorAll("form").forEach(reset);
  });

  // ---------- Dashboards: "Hide amounts" (remembered on this browser) ----------
  var moneyToggle = document.querySelector("[data-money-toggle]");
  function setMoney(hidden) {
    root.classList.toggle("hide-money", hidden);
    if (!moneyToggle) return;
    moneyToggle.setAttribute("aria-pressed", hidden ? "true" : "false");
    moneyToggle.textContent = hidden ? moneyToggle.dataset.labelShow : moneyToggle.dataset.labelHide;
  }
  if (moneyToggle) {
    var hiddenBefore = false;
    try { hiddenBefore = localStorage.getItem("tasems.money") === "hidden"; } catch (e) { /* not remembered */ }
    setMoney(hiddenBefore);
    moneyToggle.addEventListener("click", function () {
      var hidden = !root.classList.contains("hide-money");
      setMoney(hidden);
      try { localStorage.setItem("tasems.money", hidden ? "hidden" : "shown"); } catch (e) { /* not remembered */ }
    });
  }

  // ---------- Charts: tooltip on hover and keyboard focus (values also in each chart's table) ----------
  document.querySelectorAll("[data-chart]").forEach(function (figure) {
    var tip = figure.querySelector(".chart-tip");
    if (!tip) return;
    var money = figure.classList.contains("money-chart");
    function show(bar) {
      var hiddenMoney = money && root.classList.contains("hide-money");
      tip.textContent = "";
      var value = document.createElement("strong");
      value.textContent = hiddenMoney ? "••••" : bar.dataset.tipValue;
      var label = document.createElement("span");
      label.textContent = bar.dataset.tipTitle + (bar.dataset.tipDetail && !hiddenMoney ? " · " + bar.dataset.tipDetail : "");
      tip.appendChild(value);
      tip.appendChild(label);
      var box = figure.getBoundingClientRect();
      var mark = (bar.querySelector(".chart-mark") || bar).getBoundingClientRect();
      tip.style.left = (mark.left + mark.width / 2 - box.left) + "px";
      tip.style.top = (Math.max(mark.top - box.top, 16) - 6) + "px";
      tip.hidden = false;
    }
    function hide() { tip.hidden = true; }
    figure.querySelectorAll(".chart-bar").forEach(function (bar) {
      bar.addEventListener("pointerenter", function () { show(bar); });
      bar.addEventListener("focus", function () { show(bar); });
      bar.addEventListener("pointerleave", hide);
      bar.addEventListener("blur", hide);
    });
  });

  // ---------- Setup → role form: show only the place chooser that matches "Where" ----------
  document.querySelectorAll("[data-scope-form]").forEach(function (form) {
    var select = form.querySelector('select[name$="scope"]');
    if (!select) return;
    function sync() {
      form.querySelectorAll("[data-scope-only]").forEach(function (box) {
        box.hidden = box.getAttribute("data-scope-only") !== select.value;
      });
    }
    select.addEventListener("change", sync);
    sync();
  });

  // ---------- Student form: sections of the chosen class; subject group only for some classes ----------
  document.querySelectorAll("select[data-class-select]").forEach(function (classSelect) {
    var form = classSelect.form;
    var sectionSelect = form && form.querySelector("select[data-section-select]");
    var byClass = {};
    try { byClass = JSON.parse(sectionSelect.getAttribute("data-section-select") || "{}"); } catch (e) { byClass = {}; }
    function sync() {
      var names = byClass[classSelect.value] || [];
      if (sectionSelect) {
        Array.prototype.forEach.call(sectionSelect.options, function (option) {
          option.hidden = option.value !== "" && classSelect.value !== "" && names.indexOf(option.value) === -1;
        });
        if (sectionSelect.selectedOptions[0] && sectionSelect.selectedOptions[0].hidden) sectionSelect.value = "";
      }
      form.querySelectorAll("[data-for-classes]").forEach(function (box) {
        box.hidden = box.getAttribute("data-for-classes").split(",").indexOf(classSelect.value) === -1;
      });
    }
    classSelect.addEventListener("change", sync);
    sync();
  });

  // ---------- Fee payment / expense: the bank list only when "Bank" is chosen ----------
  document.querySelectorAll("form[data-payment-form], form[data-expense-form]").forEach(function (form) {
    var radioName = form.hasAttribute("data-expense-form") ? "paid_from" : "how";
    var bank = form.querySelector('select[name="bank"]');
    if (!bank) return;
    var box = bank.closest(".field") || bank;
    function sync() {
      var chosen = form.querySelector('input[name="' + radioName + '"]:checked');
      box.hidden = !chosen || chosen.value !== "bank";
    }
    form.querySelectorAll('input[name="' + radioName + '"]').forEach(function (r) { r.addEventListener("change", sync); });
    sync();
  });

  // ---------- Branch picker: type to filter (350+ branches) ----------
  document.querySelectorAll(".branch-picker").forEach(function (picker) {
    var input = picker.querySelector("[data-branch-filter]");
    var empty = picker.querySelector("[data-branch-empty]");
    if (!input) return;
    picker.addEventListener("toggle", function () {
      if (picker.open) { input.value = ""; filter(); input.focus(); }
    });
    function filter() {
      var words = input.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
      var shown = 0;
      picker.querySelectorAll("[data-branch-group]").forEach(function (group) {
        var inGroup = 0;
        group.querySelectorAll("button[data-search]").forEach(function (button) {
          var text = button.getAttribute("data-search");
          var match = words.every(function (w) { return text.indexOf(w) !== -1; });
          button.parentElement.hidden = !match;
          if (match) inGroup++;
        });
        group.hidden = inGroup === 0;
        shown += inGroup;
      });
      if (empty) empty.hidden = shown !== 0;
    }
    input.addEventListener("input", filter);
    input.addEventListener("keydown", function (event) {
      if (event.key !== "Enter") return;
      event.preventDefault();
      var first = picker.querySelector("li:not([hidden]) button[data-search]");
      if (first) first.click();
    });
  });

  // ---------- Side menu groups: one open at a time; the open one is remembered on this computer ----------
  var NAV_KEY = "tasems-nav-open-one";
  var navOpen = null;
  try { navOpen = localStorage.getItem(NAV_KEY); } catch (e) { navOpen = null; }
  function setGroup(group, open) {
    var button = group.querySelector(".nav-group-label");
    var list = group.querySelector("ul");
    if (!button || !list) return;
    button.setAttribute("aria-expanded", open ? "true" : "false");
    list.hidden = !open;
  }
  function groupKey(group) {
    var b = group.querySelector(".nav-group-label");
    return b ? b.textContent.trim() : "";
  }
  var navGroups = Array.prototype.slice.call(document.querySelectorAll("[data-nav-group]"));
  var current = navGroups.filter(function (g) { return g.hasAttribute("data-current"); })[0];
  navGroups.forEach(function (group) {
    // The group of the page you are on is the open one; otherwise the one opened last.
    setGroup(group, current ? group === current : groupKey(group) === navOpen);
  });
  document.addEventListener("click", function (event) {
    var button = event.target.closest(".nav-group-label");
    if (!button) return;
    var group = button.closest("[data-nav-group]");
    var open = button.getAttribute("aria-expanded") !== "true";
    navGroups.forEach(function (g) { setGroup(g, open && g === group); });
    navOpen = open ? groupKey(group) : "";
    try { localStorage.setItem(NAV_KEY, navOpen); } catch (e) { /* not kept: fine */ }
  });

  // ---------- Form rows that can be added: <section data-formset="prefix"> with a <template> row and [data-add-row] ----
  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-add-row]");
    if (!button) return;
    var box = button.closest("[data-formset]");
    var prefix = box.dataset.formset;
    var total = box.querySelector('input[name="' + prefix + '-TOTAL_FORMS"]');
    var html = box.querySelector("template").innerHTML.replace(/__prefix__/g, total.value);
    box.querySelector("tbody").insertAdjacentHTML("beforeend", html);
    total.value = String(Number(total.value) + 1);
    var first = box.querySelector("tbody tr:last-child input, tbody tr:last-child select");
    if (first) first.focus();
  });

  // ---------- Paid by bank: show the bank list next to it ([data-bank-toggle] + [data-bank]) ----------
  document.addEventListener("change", function (event) {
    var select = event.target.closest("[data-bank-toggle]");
    if (!select) return;
    var bank = select.form && select.form.querySelector("[data-bank]");
    if (bank) { bank.hidden = select.value !== "bank"; bank.required = select.value === "bank"; }
    var reference = select.form && select.form.querySelector("[data-reference]");
    if (reference) reference.hidden = select.value === "cash"; // a reference only for bank or JazzCash / Easypaisa
  });

  // ---------- Whole table row opens its record: <tr data-href="…"> (links, buttons and fields inside still work) ----
  document.addEventListener("click", function (event) {
    var row = event.target.closest("tr[data-href]");
    if (!row || event.target.closest("a, button, input, select, textarea, label, summary, form")) return;
    if (window.getSelection && String(window.getSelection())) return; // selecting text, not opening
    if (event.ctrlKey || event.metaKey) window.open(row.dataset.href, "_blank");
    else window.location.href = row.dataset.href;
  });

  // ---------- R88: <a data-peek href="…"> opens a CV in a pop-up on the same page (a new tab without JavaScript) ----------
  document.addEventListener("click", function (event) {
    var link = event.target.closest("a[data-peek]");
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || typeof HTMLDialogElement !== "function") return;
    event.preventDefault();
    var dialog = document.getElementById("peek-dialog");
    if (!dialog) {
      dialog = document.createElement("dialog");
      dialog.id = "peek-dialog";
      dialog.className = "peek-dialog";
      dialog.setAttribute("aria-label", link.getAttribute("aria-label") || "CV");
      var close = document.createElement("button");
      close.type = "button";
      close.className = "peek-close";
      close.setAttribute("aria-label", "Close");
      close.textContent = "\u2715";
      close.addEventListener("click", function () { peekTryClose(); });
      dialog.appendChild(close);
      dialog.appendChild(document.createElement("iframe"));
      dialog.addEventListener("click", function (e) { if (e.target === dialog) peekTryClose(); }); // the dark area
      dialog.addEventListener("cancel", function (e) { e.preventDefault(); peekTryClose(); }); // Esc
      dialog.addEventListener("close", function () {
        dialog.querySelector("iframe").src = "about:blank";
        document.documentElement.classList.remove("peek-open"); // R93-8: the page behind scrolls again
        if (dialog.dataset.changed) { delete dialog.dataset.changed; peekRefresh(); }
      });
      document.body.appendChild(dialog);
    }
    var url = link.href + (link.href.indexOf("?") === -1 ? "?" : "&") + "popup=1";
    var frame = dialog.querySelector("iframe");
    frame.title = link.getAttribute("aria-label") || "CV";
    frame.src = url;
    document.documentElement.classList.add("peek-open"); // R93-8: the page behind does not scroll under the pop-up
    dialog.showModal();
  });

  // Lead (23 Dec 2026): changes not saved yet in the pop-up are not lost without a word when it is closed.
  function peekTryClose() {
    var dialog = document.getElementById("peek-dialog");
    if (!dialog || !dialog.open) return;
    var dirty = null;
    try { dirty = dialog.querySelector("iframe").contentDocument.querySelector("form[data-dirty]"); } catch (x) { dirty = null; }
    if (dirty && !window.confirm("Changes are not saved yet. Close without saving?\n\u062a\u0628\u062f\u06cc\u0644\u06cc\u0627\u06ba \u0627\u0628\u06be\u06cc \u0645\u062d\u0641\u0648\u0638 \u0646\u06c1\u06cc\u06ba \u06c1\u0648\u0626\u06cc\u06ba\u06d4")) return;
    dialog.close();
  }
  window.peekTryClose = peekTryClose;

  // R99 (lead, 23 Dec 2026): the fee table of Receive, Edit and the family. × marks only that month's fine (Undo puts
  // it back); a changed or added fee and the ticked months change the totals at once; nothing is saved before the
  // form's own button (Save payment / Save changes), which saves everything together.
  function feeForm(form) {
    function num(v) { var n = parseFloat(String(v || "").replace(/,/g, "")); return isNaN(n) ? 0 : n; }
    function fmt(n) { return (Math.round(n * 100) / 100).toLocaleString("en-US", { maximumFractionDigits: 2 }); }
    var tables = Array.prototype.slice.call(form.querySelectorAll("[data-fee-table]"));
    function recompute() {
      var grand = 0, rowsTaken = 0, rowsAll = 0;
      tables.forEach(function (table) {
        var sums = { tuition: 0, others: 0, fine: 0, total: 0 }, anyTaken = false, addPlaced = false;
        var addLine = table.querySelector("[data-add-line]");
        var addInput = addLine && addLine.querySelector('input[name="add_amount"]');
        var addHead = addLine && addLine.querySelector('select[name="add_head"]');
        var added = addInput && (!addHead || addHead.value) ? num(addInput.value) : 0;
        table.querySelectorAll("tr[data-row]").forEach(function (row) {
          var tick = row.querySelector('input[name="months"]');
          var taken = !tick || tick.checked;
          var t = 0, o = 0, f = 0;
          row.querySelectorAll("[data-tuition]").forEach(function (el) { t += num(el.dataset.tuition); });
          row.querySelectorAll(".others [data-v]").forEach(function (el) { o += num(el.dataset.v); });
          row.querySelectorAll('.others input[name^="c_"]').forEach(function (input) {
            var paid = input.parentNode.querySelector("[data-paid]");
            o += Math.max(num(input.value) - (paid ? num(paid.dataset.paid) : 0), 0);
          });
          if (added && addLine.dataset.month === row.dataset.key) { o += added; addPlaced = true; }
          var cell = row.querySelector("[data-fine-line]");
          if (cell && !cell.classList.contains("removing")) f = num(cell.querySelector("[data-fine-amount]").dataset.v);
          var out = row.querySelector("[data-row-total]");
          if (out) out.textContent = fmt(t + o + f);
          row.classList.toggle("not-taken", !taken);
          rowsAll += 1;
          if (taken) { anyTaken = true; rowsTaken += 1; sums.tuition += t; sums.others += o; sums.fine += f; }
        });
        if (added && !addPlaced && (anyTaken || !table.querySelector("tr[data-row]"))) sums.others += added;
        sums.total = sums.tuition + sums.others + sums.fine;
        Object.keys(sums).forEach(function (k) {
          table.querySelectorAll('[data-sum="' + k + '"]').forEach(function (el) { el.textContent = fmt(sums[k]); });
        });
        grand += sums.total;
      });
      form.querySelectorAll("[data-family-total]").forEach(function (el) { el.textContent = fmt(grand); });
      var payScope = form.hasAttribute("data-receive-form") ? (form.closest("section") || form) : form;
      payScope.querySelectorAll("[data-pay-total]").forEach(function (el) { el.textContent = fmt(grand); });
      var shown = form.querySelector('input[name="shown_total"]');
      if (shown) shown.value = String(Math.round(grand * 100) / 100);
      var amount = form.querySelector('input[name="amount"]');
      if (amount && form.hasAttribute("data-receive-form")) {
        amount.value = String(Math.round(grand * 100) / 100);
        amount.readOnly = rowsAll > 1;  // several months: the ticked months decide the amount
      }
      form.querySelectorAll("[data-months-count]").forEach(function (el) { el.textContent = String(rowsTaken); });
    }
    function mark(cell, removing) {
      cell.classList.toggle("removing", removing);
      cell.querySelectorAll('input[name="remove_fine"]').forEach(function (b) { b.checked = removing; });
      cell.querySelector("[data-remove-fine]").hidden = removing;
      cell.querySelector("[data-undo-fine]").hidden = !removing;
      form.dataset.dirty = "1";
      recompute();
    }
    form.querySelectorAll("[data-fine-line]").forEach(function (cell) {
      var remove = cell.querySelector("[data-remove-fine]");
      if (!remove) return;
      remove.addEventListener("click", function () { mark(cell, true); });
      cell.querySelector("[data-undo-fine]").addEventListener("click", function () { mark(cell, false); remove.focus(); });
      if (cell.classList.contains("removing")) mark(cell, true);
    });
    // Months are always taken oldest first: ticking a month ticks every older one, unticking unticks every newer one.
    tables.forEach(function (table) {
      var boxes = Array.prototype.slice.call(table.querySelectorAll('input[name="months"]'));
      boxes.forEach(function (box) {
        box.addEventListener("change", function () {
          var i = +box.dataset.index;
          boxes.forEach(function (b) {
            var j = +b.dataset.index;
            if (box.checked && j < i) b.checked = true;
            if (!box.checked && j > i) b.checked = false;
          });
          if (!boxes.some(function (b) { return b.checked; })) boxes[0].checked = true;  // at least the oldest month
          recompute();
        });
      });
    });
    form.addEventListener("input", function (e) {
      if (e.target.name === "amount") return;  // a part payment typed by hand stays as typed
      form.dataset.dirty = "1"; recompute();
    });
    form.addEventListener("change", function (e) { if (e.target.name !== "amount") form.dataset.dirty = "1"; });
    form.addEventListener("submit", function () { delete form.dataset.dirty; });
    recompute();
    delete form.dataset.dirty;
  }
  // R103 (lead, 28 Dec 2026): Fee record — months ticked oldest first; the count and the amount of the ticked months.
  document.querySelectorAll("form[data-record-form]").forEach(function (form) {
    var boxes = Array.prototype.slice.call(form.querySelectorAll("input[data-record-tick]"));
    boxes.sort(function (a, b) { return a.value < b.value ? -1 : a.value > b.value ? 1 : 0; });
    function sum() {
      var n = 0, t = 0;
      boxes.forEach(function (b) { if (b.checked) { n += 1; t += parseFloat(b.dataset.amount) || 0; } });
      var c = form.querySelector("[data-record-count]"), a = form.querySelector("[data-record-total]");
      if (c) c.textContent = String(n);
      if (a) a.textContent = Math.round(t).toLocaleString("en-US");
    }
    boxes.forEach(function (box, i) {
      box.addEventListener("change", function () {
        boxes.forEach(function (b, j) {
          if (box.checked && j < i) b.checked = true;
          if (!box.checked && j > i) b.checked = false;
        });
        sum();
      });
    });
    sum();
  });
  // R103: Edit one month — the month's total follows the boxes.
  document.querySelectorAll("form[data-month-form]").forEach(function (form) {
    function recompute() {
      var t = 0;
      form.querySelectorAll("[data-v]").forEach(function (el) { t += parseFloat(el.dataset.v) || 0; });
      form.querySelectorAll("input.amt").forEach(function (i) { t += parseFloat(i.value) || 0; });
      var out = form.querySelector("[data-month-total]");
      if (out) out.textContent = Math.round(t).toLocaleString("en-US");
    }
    form.addEventListener("input", function () { form.dataset.dirty = "1"; recompute(); });
    form.addEventListener("submit", function () { delete form.dataset.dirty; });
  });
  var feeForms = [];
  document.querySelectorAll("[data-fee-table]").forEach(function (table) {
    var form = table.closest("form") || (table.closest("[data-fee-form]"));
    if (form && feeForms.indexOf(form) < 0) feeForms.push(form);
  });
  feeForms.forEach(feeForm);

  // Lead (23 Dec 2026): a save in the pop-up keeps it open; when it is closed only the list behind is fetched again,
  // so the search, the filters and the place on the page stay as they were.
  window.addEventListener("message", function (event) {
    if (event.origin !== window.location.origin || event.data !== "tasems:changed") return;
    if (window.tasemsForgetPictures) window.tasemsForgetPictures();
    var dialog = document.getElementById("peek-dialog");
    if (dialog) dialog.dataset.changed = "1";
  });
  function peekRefresh() {
    if (window.tasemsForgetPictures) window.tasemsForgetPictures();
    var live = document.getElementById("live-results");
    if (!live || !window.fetch) { window.location.reload(); return; }
    var y = window.scrollY;
    fetch(window.location.href, { credentials: "same-origin", headers: { "X-Requested-With": "fetch" } })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (html) {
        var fresh = new DOMParser().parseFromString(html, "text/html").getElementById("live-results");
        if (!fresh) throw new Error("no list");
        live.innerHTML = fresh.innerHTML;
        window.scrollTo(0, y);
      })
      .catch(function () { window.location.reload(); });
  }

  // ---------- R93-6: the Shortlist bar of the CV bank shows only while CVs are ticked ----------
  function tickBars() {
    document.querySelectorAll("form[data-tick-bar]").forEach(function (bar) {
      var boxes = document.querySelectorAll('input[type="checkbox"][form="' + bar.id + '"]');
      var n = Array.prototype.filter.call(boxes, function (b) { return b.checked; }).length;
      bar.hidden = n === 0;
      var label = bar.querySelector("[data-tick-count]");
      if (label) label.textContent = n === 1 ? label.dataset.one : n + " " + label.dataset.many;
    });
  }
  document.addEventListener("change", function (event) {
    if (event.target.matches && event.target.matches('input[type="checkbox"][form]')) tickBars();
  });
  document.addEventListener("click", function (event) {
    var clear = event.target.closest("[data-tick-clear]");
    if (clear) {
      var bar = clear.closest("form");
      document.querySelectorAll('input[type="checkbox"][form="' + bar.id + '"]').forEach(function (b) { b.checked = false; });
      tickBars();
    }
    var opener = event.target.closest("[data-open-details]"); // R93-10: "Open a vacancy" opens its form
    if (opener) {
      var box = document.getElementById(opener.dataset.openDetails);
      if (box) { event.preventDefault(); box.open = true; box.scrollIntoView({ behavior: "smooth", block: "start" }); }
    }
  });
  tickBars();

  // ---------- Print: <button data-print>; a full list opened with ?print=1 prints itself ----------
  document.addEventListener("click", function (event) {
    if (event.target.closest("[data-print]")) window.print();
  });
  // <form data-print-slip>: the slip goes straight to the receipt printer; a short note says whether it printed.
  function slipNote(text, ok) {
    var note = document.getElementById("slip-note");
    if (!note) {
      note = document.createElement("div");
      note.id = "slip-note";
      note.setAttribute("role", "status");
      note.style.cssText = "position:fixed;inset-inline-end:16px;bottom:16px;z-index:50;max-width:420px;padding:12px 16px;" +
        "border-radius:10px;color:#fff;box-shadow:0 6px 24px rgba(0,0,0,.2);font-weight:600";
      document.body.appendChild(note);
    }
    note.style.background = ok ? "#1e7a46" : "#b42318";
    note.textContent = text;
    clearTimeout(note.hideTimer);
    note.hidden = false;
    note.hideTimer = setTimeout(function () { note.hidden = true; }, ok ? 3000 : 8000);
  }
  document.addEventListener("submit", function (event) {
    var form = event.target.closest("form[data-print-slip]");
    if (!form || !window.fetch) return;
    event.preventDefault();
    var button = form.querySelector("button");
    if (button) button.disabled = true;
    fetch(form.action, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" }, credentials: "same-origin" })
      .then(function (r) { return r.json(); })
      .then(function (d) { slipNote(d.message, d.ok); })
      .catch(function () { slipNote(form.dataset.failed, false); })
      .then(function () { if (button) button.disabled = false; });
  });
  // ---------- Search while typing (R11-3): <form data-live-search="#results"> with a search box ----------
  // A moment after typing stops, the page asks TASEMS for the matching rows (the whole list, not only this page)
  // and puts them in place of #results; clearing the box shows everyone again. Enter still works without scripts.
  document.querySelectorAll("form[data-live-search]").forEach(function (form) {
    var target = document.querySelector(form.dataset.liveSearch);
    var box = form.querySelector("input[type=search]");
    if (!target || !box) return;
    var timer = null, asked = 0;
    function run() {
      var params = new URLSearchParams(new FormData(form));
      params.delete("page");
      var url = (form.getAttribute("action") || window.location.pathname) + "?" + params.toString();
      var mine = ++asked;
      target.setAttribute("aria-busy", "true");
      fetch(url, { headers: { "X-Requested-With": "live-search" }, credentials: "same-origin" })
        .then(function (response) { return response.text(); })
        .then(function (html) {
          if (mine !== asked) return;  // a newer search is on its way
          var found = new DOMParser().parseFromString(html, "text/html").querySelector(form.dataset.liveSearch);
          if (found) target.innerHTML = found.innerHTML;
          window.history.replaceState(null, "", url);
        })
        .catch(function () {})
        .then(function () { if (mine === asked) target.removeAttribute("aria-busy"); });
    }
    box.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(run, 300); });
    form.querySelectorAll("select").forEach(function (select) { select.addEventListener("change", run); });
    // R96: the month, date and status chips (Not paid / Paid / All) filter at once too
    form.querySelectorAll("input[type=radio], input[type=month], input[type=date]").forEach(function (input) {
      input.addEventListener("change", run);
    });
  });

  // ---------- R96-12 (lead, 23 Dec 2026): <button data-wa-share data-jpg data-wa data-text> — the fee voucher goes to
  // the parent's WhatsApp as a JPG picture, never a PDF. Phone: the share menu with the picture (choose WhatsApp);
  // computer: the picture is copied (and saved in Downloads), and WhatsApp Web opens on the parent's chat — press
  // Ctrl+V there, then Send. ----------
  var waFiles = {};
  // R102-4 (lead, 28 Dec 2026): a picture fetched early is kept only a short time, and is forgotten as soon as
  // anything is saved in the pop-up — otherwise the voucher as it was before an Edit went to WhatsApp.
  var WA_KEEP_MS = 20000;
  window.tasemsForgetPictures = function () { waFiles = {}; };
  function waFile(button) {  // fetched when the mouse comes over the button, so the tap is quick
    var url = button.dataset.jpg, kept = waFiles[url];
    if (!kept || Date.now() - kept.at > WA_KEEP_MS) {
      kept = waFiles[url] = { at: Date.now(), file: waFetch(button) };
      kept.file.catch(function () { if (waFiles[url] === kept) delete waFiles[url]; });
    }
    return kept.file;
  }
  document.addEventListener("mouseover", function (event) {
    var button = event.target.closest && event.target.closest("[data-wa-share]");
    if (button && window.fetch && window.File) waFile(button).catch(function () {});
  });
  function waFetch(button) {
    return fetch(button.dataset.jpg, { credentials: "same-origin", cache: "no-store" }).then(function (r) {
      if (!r.ok || (r.headers.get("Content-Type") || "").indexOf("image/jpeg") !== 0) throw new Error("no picture");
      return r.blob();
    }).then(function (blob) {
      return new File([blob], (button.dataset.name || "Fee voucher").replace(/[^A-Za-z0-9 .-]+/g, "") + ".jpg", { type: "image/jpeg" });
    });
  }
  function waPng(file) {  // the clipboard takes PNG only
    return createImageBitmap(file).then(function (img) {
      var c = document.createElement("canvas");
      c.width = img.width; c.height = img.height; c.getContext("2d").drawImage(img, 0, 0);
      return new Promise(function (done, fail) {
        c.toBlob(function (png) { if (png) done(png); else fail(new Error("no png")); }, "image/png");
      });
    });
  }
  // Lead (23 Dec 2026): the copy is started inside the click itself (the picture is handed over as a promise), so
  // the browser cannot refuse it for taking too long; it only counts as copied when the browser says it is written.
  function waCopy(button) {
    if (!navigator.clipboard || !navigator.clipboard.write || !window.ClipboardItem || !window.createImageBitmap) {
      return Promise.reject(new Error("no clipboard"));
    }
    var png = waFile(button).then(waPng);
    try {
      return navigator.clipboard.write([new ClipboardItem({ "image/png": png })]);
    } catch (x) {  // an older browser: a ready picture only
      return png.then(function (blob) { return navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]); });
    }
  }
  function waSave(file) {
    var url = URL.createObjectURL(file), link = document.createElement("a");
    link.href = url; link.download = file.name; document.body.appendChild(link); link.click(); link.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
  }
  function waNote(button, text, kind, sticky) {
    var note = document.getElementById("wa-note");
    if (!note) {
      note = document.createElement("div");
      note.id = "wa-note";
      note.setAttribute("role", "status");
      var close = document.createElement("button");
      close.type = "button"; close.className = "wa-note-close"; close.setAttribute("aria-label", "Close"); close.textContent = "\u00d7";
      close.addEventListener("click", function () { note.hidden = true; });
      var body = document.createElement("div");
      body.className = "wa-note-body";
      note.appendChild(body); note.appendChild(close);
      document.body.appendChild(note);
    }
    note.className = "wa-note" + (kind ? " " + kind : "");
    var lines = String(text).split("\n");
    var body = note.querySelector(".wa-note-body");
    body.textContent = "";
    lines.forEach(function (line, i) {
      var el = document.createElement(i === 0 ? "strong" : "span");
      el.textContent = line;
      if (/[\u0600-\u06ff]/.test(line)) { el.dir = "rtl"; el.lang = "ur"; }
      body.appendChild(el);
    });
    note.hidden = false;
    clearTimeout(note._t);
    note._t = setTimeout(function () { note.hidden = true; }, sticky ? 90000 : 9000);
  }
  // Lead (23 Dec 2026): on a computer the parent's chat opens in the WhatsApp Desktop app (whatsapp://), the picture is
  // only copied (saved in Downloads only when the browser will not copy it), then Ctrl+V and Send. WhatsApp Web
  // opens only when the desktop app does not answer.
  function waDesktop(digits, text) {
    var left = false;
    function gone() { left = true; }
    window.addEventListener("blur", gone, { once: true });
    window.location.href = "whatsapp://send?phone=" + digits + (text ? "&text=" + encodeURIComponent(text) : "");
    return new Promise(function (done) {
      setTimeout(function () { window.removeEventListener("blur", gone); done(left || document.hidden); }, 1800);
    });
  }
  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-wa-share]");
    if (!button || !window.fetch || !window.File) return;
    event.preventDefault();
    var phone = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    var digits = (button.dataset.wa || "").replace(/\D+/g, "");
    var text = button.dataset.text || "";
    button.setAttribute("aria-busy", "true");
    var copying = phone ? null : waCopy(button);  // started now, while the click still counts
    if (copying) {
      copying.catch(function () {});
      waNote(button, "Copying the voucher picture\u2026\nWhatsApp opens in a moment: then press Ctrl+V and Enter.", "", true);
    }
    waFile(button).then(function (file) {
      var canShare = false;
      try { canShare = !!(navigator.share && navigator.canShare && navigator.canShare({ files: [file] })); } catch (x) { canShare = false; }
      if (phone && canShare) {
        return navigator.share({ files: [file], text: text }).catch(function (x) {
          if (x && x.name !== "AbortError") throw x;
        });
      }
      return (copying || waCopy(button)).then(function () { return true; }, function () { waSave(file); return false; })
        .then(function (copied) {
          // Shown before WhatsApp opens, and it stays: on a computer only the picture goes (no text in the box).
          waNote(button, copied
            ? "\u2714 Voucher picture copied.\nIn the WhatsApp chat press Ctrl+V, then Enter."
            : "\u2716 The picture was NOT copied (this browser refused).\nIt is saved in Downloads: in WhatsApp click the paperclip, choose the picture, then Send.",
            copied ? "ok" : "bad", true);
          return new Promise(function (done) { setTimeout(done, 700); }).then(function () {
            return waDesktop(digits, "");
          }).then(function (opened) {
            if (!opened) window.open("https://web.whatsapp.com/send?phone=" + digits, "_blank", "noopener");
          });
        });
    }).catch(function () {
      waNote(button, "The voucher picture could not be made. Check the internet and try again.");
    }).then(function () { button.removeAttribute("aria-busy"); });
  });

  // ---------- R96-22 (lead, 23 Dec 2026): Receive — tick the months to take now, always the oldest first. Ticking a
  // month ticks every older one; unticking a month unticks every newer one; Received is their total. ----------
  document.querySelectorAll("[data-month-pick]").forEach(function (pick) {
    var form = pick.closest("form");
    var amount = form && form.querySelector('input[name="amount"]');
    var boxes = Array.prototype.slice.call(pick.querySelectorAll('input[name="months"]'));
    function total() {
      var sum = 0;
      boxes.forEach(function (b) { if (b.checked) sum += parseFloat(b.dataset.amount) || 0; });
      if (amount) { amount.value = String(Math.round(sum * 100) / 100); amount.readOnly = true; }
    }
    boxes.forEach(function (box) {
      box.addEventListener("change", function () {
        var i = +box.dataset.index;
        boxes.forEach(function (b) {
          var j = +b.dataset.index;
          if (box.checked && j < i) b.checked = true;
          if (!box.checked && j > i) b.checked = false;
        });
        if (!boxes.some(function (b) { return b.checked; })) boxes[0].checked = true;  // at least the oldest month
        total();
      });
    });
    total();
  });

  // ---------- R96: Receive — "Print receipt on the thermal printer" stays ticked (or not) on this computer ----------
  document.querySelectorAll("input[type=checkbox][data-remember]").forEach(function (box) {
    try {
      var kept = window.localStorage.getItem(box.dataset.remember);
      if (kept !== null) box.checked = kept === "1";
      box.addEventListener("change", function () { window.localStorage.setItem(box.dataset.remember, box.checked ? "1" : "0"); });
    } catch (x) { /* private window: no memory */ }
  });

  // ---------- Tick all + total of the ticked rows (Pay employees, R14-2): [data-check-all], [data-amount] ----------
  function payTotals(form) {
    var n = 0, total = 0;
    form.querySelectorAll("input[data-amount]").forEach(function (box) {
      if (box.checked) { n += 1; total += parseFloat(box.dataset.amount) || 0; }
    });
    var a = form.querySelector("[data-ticked]"), b = form.querySelector("[data-ticked-total]");
    if (a) a.textContent = String(n);
    if (b) b.textContent = Math.round(total).toLocaleString("en-PK");
  }
  document.addEventListener("change", function (event) {
    var form = event.target.closest("form");
    if (!form) return;
    if (event.target.matches("[data-check-all]")) {
      form.querySelectorAll("input[data-amount]").forEach(function (box) { box.checked = event.target.checked; });
    }
    if (event.target.matches("[data-check-all], input[data-amount]")) payTotals(form);
  });

  // ---------- Marks of a section on one table (R14-7, R14-10): Enter = next student, red above the total,
  // total and percentage while typing ----------
  function marksRow(row) {
    var sum = 0, total = 0, done = true;
    row.querySelectorAll("input.mark").forEach(function (input) {
      var max = parseFloat(input.dataset.total) || 0, text = input.value.trim().toUpperCase();
      total += max;
      if (text === "") { done = false; input.classList.remove("bad"); return; }
      if (text === "A" || text === "ABS" || text === "ABSENT") { input.classList.remove("bad"); return; }
      var value = Number(text);
      var bad = isNaN(value) || value < 0 || value > max || Math.round(value * 2) !== value * 2;
      input.classList.toggle("bad", bad);
      if (bad) done = false;
      else sum += value;
    });
    var s = row.querySelector("[data-sum]"), p = row.querySelector("[data-pct]");
    if (s) s.textContent = sum ? String(Math.round(sum * 2) / 2) : "";
    if (p) p.textContent = done && total ? (Math.round(sum * 10000 / total) / 100).toFixed(2) : "";
  }
  document.querySelectorAll("form[data-marks-grid] tr[data-row]").forEach(marksRow);
  document.addEventListener("input", function (event) {
    if (!event.target.matches("form[data-marks-grid] input.mark")) return;
    marksRow(event.target.closest("tr"));
  });
  document.addEventListener("change", function (event) {
    if (!event.target.matches("form[data-marks-grid] select.rate")) return;
    event.target.className = "rate rate-" + event.target.value;
  });
  document.addEventListener("keydown", function (event) {
    var input = event.target;
    if (event.key !== "Enter" || !input.matches("form[data-marks-grid] input.mark")) return;
    event.preventDefault();
    var cell = input.closest("td"), row = input.closest("tr");
    var index = Array.prototype.indexOf.call(row.children, cell);
    var next = row.nextElementSibling;
    var target = next && next.children[index] && next.children[index].querySelector("input");
    if (target) { target.focus(); target.select(); }
  });

  // ---------- An ordered list set by dragging or arrows (R19-6): <ol data-sortable> of <li draggable> ----------
  var dragged = null;
  document.addEventListener("dragstart", function (event) {
    var li = event.target.closest && event.target.closest("[data-sortable] > li");
    if (!li) return;
    dragged = li;
    li.classList.add("dragging");
    event.dataTransfer.effectAllowed = "move";
    try { event.dataTransfer.setData("text/plain", ""); } catch (e) { /* some browsers need data */ }
  });
  document.addEventListener("dragover", function (event) {
    var li = event.target.closest && event.target.closest("[data-sortable] > li");
    if (!li || !dragged || li === dragged || li.parentNode !== dragged.parentNode) return;
    event.preventDefault();
    var box = li.getBoundingClientRect();
    var after = event.clientY > box.top + box.height / 2;
    li.parentNode.insertBefore(dragged, after ? li.nextSibling : li);
  });
  document.addEventListener("dragend", function () {
    if (dragged) dragged.classList.remove("dragging");
    dragged = null;
  });
  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-sortable] [data-move]");
    if (!button) return;
    var li = button.closest("li");
    if (button.dataset.move === "up" && li.previousElementSibling) li.parentNode.insertBefore(li, li.previousElementSibling);
    if (button.dataset.move === "down" && li.nextElementSibling) li.parentNode.insertBefore(li.nextElementSibling, li);
    button.focus();
  });

  if (document.body.hasAttribute("data-autoprint")) {
    window.addEventListener("load", function () { window.print(); });
  }

  // ---------- Month picker (R29, project lead 1 Dec 2026) ----------
  // Every <input type="month"> becomes one button: a click anywhere on it opens a calendar of the twelve months with
  // the year (‹ ›); choosing a month fills the box and, in a "show" (GET) form, updates the page at once — so the
  // Show button is not needed. Without this file the plain month box and Show still work.
  (function monthPickers() {
    var lang = root.getAttribute("lang") || "en";
    var monthName = function (m, style) {
      try { return new Intl.DateTimeFormat(lang, { month: style, timeZone: "UTC" }).format(new Date(Date.UTC(2026, m, 1))); }
      catch (e) { return ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m]; }
    };
    var parse = function (v) { var p = /^(\d{4})-(\d{2})$/.exec(v || ""); return p ? { y: +p[1], m: +p[2] - 1 } : null; };
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    var open = null;
    function close() { if (open) { open.panel.hidden = true; open.button.setAttribute("aria-expanded", "false"); open = null; } }
    // The ‹ › year buttons are drawn again on each press, so the pressed one is no longer on the page: that is not
    // a click outside (lead, 23 Dec 2026: the calendar would not go to 2027).
    document.addEventListener("click", function (e) { if (open && e.target.isConnected && !open.wrap.contains(e.target)) close(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && open) { var b = open.button; close(); b.focus(); } });

    Array.prototype.forEach.call(document.querySelectorAll('input[type="month"]'), function (input, n) {
      var form = input.form;
      var autoSubmit = form && (form.getAttribute("method") || "get").toLowerCase() === "get";
      var now = new Date();
      var wrap = document.createElement("span");
      wrap.className = "month-picker";
      input.parentNode.insertBefore(wrap, input);
      wrap.appendChild(input);
      input.classList.add("month-picker-input");
      input.tabIndex = -1;
      input.setAttribute("aria-hidden", "true");
      var button = document.createElement("button");
      button.type = "button";
      button.className = "month-picker-button";
      button.setAttribute("aria-haspopup", "dialog");
      button.setAttribute("aria-expanded", "false");
      var label = input.labels && input.labels[0] ? input.labels[0].textContent.trim() : (input.getAttribute("aria-label") || "Month");
      button.setAttribute("aria-label", label);
      wrap.appendChild(button);
      var panel = document.createElement("div");
      panel.className = "month-picker-panel";
      panel.setAttribute("role", "dialog");
      panel.hidden = true;
      wrap.appendChild(panel);
      var shownYear;

      function show() {
        var v = parse(input.value);
        button.innerHTML = "";
        var text = document.createElement("span");
        text.textContent = v ? monthName(v.m, "long") + " " + v.y : "—";
        button.appendChild(text);
        button.insertAdjacentHTML("beforeend", '<svg class="icon" aria-hidden="true"><use href="/static/icons/icons.svg#i-calendar-check"></use></svg>');
      }
      function draw() {
        var v = parse(input.value);
        var min = parse(input.min), max = parse(input.max);
        panel.innerHTML = "";
        var head = document.createElement("div");
        head.className = "month-picker-head";
        var prev = document.createElement("button"), next = document.createElement("button"), year = document.createElement("strong");
        prev.type = next.type = "button";
        prev.className = next.className = "month-picker-step";
        prev.textContent = "‹"; next.textContent = "›";
        prev.setAttribute("aria-label", String(shownYear - 1)); next.setAttribute("aria-label", String(shownYear + 1));
        year.textContent = shownYear;
        prev.addEventListener("click", function () { shownYear -= 1; draw(); });
        next.addEventListener("click", function () { shownYear += 1; draw(); });
        head.appendChild(prev); head.appendChild(year); head.appendChild(next);
        panel.appendChild(head);
        var grid = document.createElement("div");
        grid.className = "month-picker-grid";
        for (var m = 0; m < 12; m++) {
          var b = document.createElement("button");
          b.type = "button";
          b.textContent = monthName(m, "short");
          b.dataset.value = shownYear + "-" + pad(m + 1);
          if (v && v.y === shownYear && v.m === m) { b.className = "on"; b.setAttribute("aria-current", "true"); }
          if (shownYear === now.getFullYear() && m === now.getMonth()) b.classList.add("today");
          var key = shownYear * 12 + m;
          if ((min && key < min.y * 12 + min.m) || (max && key > max.y * 12 + max.m)) b.disabled = true;
          b.addEventListener("click", function () {
            input.value = this.dataset.value;
            input.dispatchEvent(new Event("change", { bubbles: true }));
            show();
            close();
            button.focus();
            if (autoSubmit) { if (form.requestSubmit) form.requestSubmit(); else form.submit(); }
          });
          grid.appendChild(b);
        }
        panel.appendChild(grid);
      }
      button.addEventListener("click", function () {
        if (open && open.button === button) { close(); return; }
        close();
        var v = parse(input.value);
        shownYear = v ? v.y : now.getFullYear();
        draw();
        panel.hidden = false;
        button.setAttribute("aria-expanded", "true");
        open = { wrap: wrap, panel: panel, button: button };
        var on = panel.querySelector("button.on") || panel.querySelector(".month-picker-grid button:not([disabled])");
        if (on) on.focus();
      });
      show();
      // A "show" form with only the month in it: its Show button is not needed any more.
      if (autoSubmit) {
        var fields = Array.prototype.filter.call(form.elements, function (el) {
          return el !== input && !el.classList.contains("month-picker-button") && el.type !== "hidden" &&
            el.type !== "submit" && el.tagName !== "BUTTON" && el.tagName !== "FIELDSET";
        });
        if (!fields.length) {
          Array.prototype.forEach.call(form.querySelectorAll('button[type="submit"], input[type="submit"]'), function (b) {
            b.hidden = true;
          });
        }
      }
    });
  })();
  // ---------- R41/R60 class timetable editor: pick a subject, click or drag across boxes; clashes before saving ----------
  (function () {
    var form = document.querySelector("form[data-tt-editor]");
    var table = document.querySelector("table[data-tt][data-tt-defaults]");
    if (!form || !table) return;
    var data = {};
    try { data = JSON.parse(document.getElementById("tt-editor-data").textContent || "{}"); } catch (e) { data = {}; }
    var subjects = data.subjects || {}, staff = data.staff || {}, busy = data.busy || {};
    var cells = Array.prototype.slice.call(table.querySelectorAll("td.tt-cell"));
    var chips = Array.prototype.slice.call(form.querySelectorAll(".tt-chip"));
    var active = chips.length ? chips[0].getAttribute("data-subject") : "";
    form.classList.add("tt-palette-on");
    function sel(cell, cls) { return cell.querySelector(cls); }
    function paint(cell) {
      var s = sel(cell, ".tt-subject"), t = sel(cell, ".tt-teacher"), fill = sel(cell, ".tt-fill");
      if (!s || !fill) return;
      var info = subjects[s.value];
      cell.className = cell.className.replace(/\bc\d\b/g, "").replace(/\btt-on\b|\btt-clash\b/g, "").trim();
      cell.removeAttribute("title");
      if (!info) { fill.innerHTML = ""; return; }
      cell.classList.add("tt-on", "c" + info.colour);
      var later = t && t.value === "none";  // R70-B: no teacher for now — only the subject, never a clash
      var who = t && t.value && staff[t.value] ? staff[t.value] : null;
      var name = who ? who.name : info.teacher;
      var key = later ? "" : (who ? who.key : info.key);
      // R70-C: the sections ticked under "Combined with" sit together with this class — not a clash with them
      var together = Array.prototype.map.call(cell.querySelectorAll(".tt-combine input:checked"), function (i) { return i.getAttribute("data-name"); });
      var other = key && busy[cell.getAttribute("data-key")] ? busy[cell.getAttribute("data-key")][key] : "";
      if (other && together.indexOf(other) !== -1) other = "";
      var b = document.createElement("b"); b.textContent = info.name;
      var small = document.createElement("small");
      small.textContent = other ? "⚠ " + (document.body.getAttribute("data-t-also-in") || "also in") + " " + other
        : later ? (document.body.getAttribute("data-t-teacher-later") || "teacher later")
        : (name || (document.body.getAttribute("data-t-no-teacher") || "no teacher"));
      if (who) small.classList.add("own");
      if (later) small.classList.add("later");
      fill.innerHTML = ""; fill.appendChild(b); fill.appendChild(small);
      if (together.length) { var comb = document.createElement("small"); comb.className = "comb"; comb.textContent = "+ " + together.join(" + "); fill.appendChild(comb); }
      if (other) { cell.classList.add("tt-clash"); cell.title = name + " — " + other; }
    }
    function counts() {
      var n = {}, filled = 0;
      cells.forEach(function (c) { var v = sel(c, ".tt-subject").value; if (v) { n[v] = (n[v] || 0) + 1; filled++; } });
      Array.prototype.forEach.call(form.querySelectorAll("[data-count]"), function (el) {
        var id = el.getAttribute("data-count"), k = n[id] || 0, want = subjects[id] && subjects[id].week;
        el.textContent = String(k);
        var chip = el.closest(".tt-chip");
        chip.classList.toggle("over", !!want && k > want);
        chip.classList.toggle("full", !!want && k === want);
      });
      var summary = form.querySelector("[data-tt-summary]");
      if (summary) summary.textContent = filled + " / " + cells.length + " " + (document.body.getAttribute("data-t-filled") || "filled");
      var clashes = table.querySelectorAll("td.tt-clash");
      var box = document.querySelector("[data-tt-clash-box]"), text = document.querySelector("[data-tt-clash-text]");
      if (box && text) {
        box.hidden = !clashes.length;
        text.textContent = Array.prototype.map.call(clashes, function (c) { return c.title; }).join(" · ");
      }
    }
    function set(cell, subject) {
      var s = sel(cell, ".tt-subject"), t = sel(cell, ".tt-teacher");
      if (!s) return;
      if (s.value !== subject) { s.value = subject; if (t) t.value = ""; }
      paint(cell);
    }
    cells.forEach(paint);
    counts();
    // R70-C: a combined lecture changes in the other sections too — ask before saving such a change
    function state(c) {
      return [sel(c, ".tt-subject").value, sel(c, ".tt-teacher") ? sel(c, ".tt-teacher").value : "",
        Array.prototype.map.call(c.querySelectorAll(".tt-combine input:checked"), function (i) { return i.value; }).join(",")].join("|");
    }
    var before = {};
    cells.forEach(function (c) { if (c.hasAttribute("data-combined")) before[c.getAttribute("data-key")] = state(c); });
    form.addEventListener("submit", function (e) {
      var names = [];
      cells.forEach(function (c) {
        var k = c.getAttribute("data-key");
        if (k in before && before[k] !== state(c)) names.push(c.getAttribute("data-combined"));
      });
      if (names.length && !window.confirm((document.body.getAttribute("data-t-combined-ask") || "These lectures are combined; the change is saved in the other sections too:") + " " + names.join("; "))) e.preventDefault();
    });
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        active = chip.getAttribute("data-subject");
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
      });
    });
    var dragging = false;
    table.addEventListener("pointerdown", function (e) {
      var cell = e.target.closest("td.tt-cell");
      if (!cell || e.target.closest(".tt-more") || e.target.closest(".tt-selects")) return;
      e.preventDefault();
      dragging = true;
      set(cell, active); counts();
    });
    table.addEventListener("pointerover", function (e) {
      if (!dragging) return;
      // R66: paint only while the button is still held — a missed "button up" (e.g. the browser took over the drag)
      // must never leave the mouse painting every box it passes over
      if (e.pointerType === "mouse" && !(e.buttons & 1)) { dragging = false; return; }
      var cell = e.target.closest("td.tt-cell");
      if (cell) { set(cell, active); counts(); }
    });
    function stop() { dragging = false; }
    document.addEventListener("pointerup", stop);
    document.addEventListener("pointercancel", stop);
    document.addEventListener("dragstart", stop);
    window.addEventListener("blur", stop);
    table.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse" && !(e.buttons & 1)) stop(); });
    table.addEventListener("click", function (e) {
      var more = e.target.closest(".tt-more");
      if (more) { var cell = more.closest("td.tt-cell"); cell.classList.toggle("tt-show"); var t = sel(cell, ".tt-teacher"); if (t && cell.classList.contains("tt-show")) t.focus(); }
    });
    table.addEventListener("keydown", function (e) {
      var cell = e.target.closest("td.tt-cell");
      if (cell && e.target === cell && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); set(cell, active); counts(); }
    });
    cells.forEach(function (c) { c.tabIndex = 0; });
    form.addEventListener("change", function (e) {
      var cell = e.target.closest("td.tt-cell");
      if (cell) { paint(cell); counts(); }
    });
    function copy(fromDay, toDays) {
      cells.filter(function (c) { return c.getAttribute("data-day") === fromDay; }).forEach(function (src) {
        var row = src.getAttribute("data-row");
        toDays.forEach(function (day) {
          var cell = table.querySelector('td.tt-cell[data-day="' + day + '"][data-row="' + row + '"]');
          if (!cell) return;
          sel(cell, ".tt-subject").value = sel(src, ".tt-subject").value;
          sel(cell, ".tt-teacher").value = sel(src, ".tt-teacher").value;
          paint(cell);
        });
      });
      counts();
      form.dispatchEvent(new Event("change", { bubbles: true }));
    }
    var c1 = form.querySelector("[data-tt-copy]"), c2 = form.querySelector("[data-tt-copy-fri]"), clear = form.querySelector("[data-tt-clear]");
    if (c1) c1.addEventListener("click", function () { copy("0", ["1", "2", "3"]); });
    if (c2) c2.addEventListener("click", function () { copy("3", ["4"]); });
    if (clear) clear.addEventListener("change", function () {
      var d = clear.value;
      if (d === "") return;
      cells.forEach(function (c) { if (c.getAttribute("data-day") === d) set(c, ""); });
      clear.value = ""; counts();
    });
  })();

  // ---------- R60 phones: a class timetable one day at a time, today first ----------
  Array.prototype.forEach.call(document.querySelectorAll("[data-tt-phone]"), function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll("[data-day-tab]"));
    var panels = Array.prototype.slice.call(box.querySelectorAll("[data-day-panel]"));
    if (!tabs.length) return;
    function show(day) {
      tabs.forEach(function (t) { var on = t.getAttribute("data-day-tab") === day; t.classList.toggle("on", on); if (on) t.setAttribute("aria-current", "true"); else t.removeAttribute("aria-current"); });
      panels.forEach(function (p) { p.hidden = p.getAttribute("data-day-panel") !== day; });
    }
    var start = box.querySelector("[data-day-tab].on") || tabs[0];
    show(start.getAttribute("data-day-tab"));
    tabs.forEach(function (t) { t.addEventListener("click", function (e) { e.preventDefault(); show(t.getAttribute("data-day-tab")); }); });
  });

  // ---------- R60 bell times: “+ Add next period” fills the start time; Lecture / Break colours the row ----------
  (function () {
    var form = document.querySelector("form[data-bell-form]");
    if (!form) return;
    var tbody = form.querySelector(".bell-rows tbody"), tpl = form.querySelector("template[data-bell-template]");
    var total = form.querySelector('input[name$="-TOTAL_FORMS"]');
    function mins(v) { var m = /^(\d{1,2}):(\d{2})/.exec(v || ""); return m ? (+m[1]) * 60 + (+m[2]) : null; }
    function hhmm(n) { n = ((n % 1440) + 1440) % 1440; var h = Math.floor(n / 60), m = n % 60; return (h < 10 ? "0" : "") + h + ":" + (m < 10 ? "0" : "") + m; }
    // R68: the row's type decides lecture or break; a break type shows its icon in the number column
    var icons = {};
    try { icons = JSON.parse(form.getAttribute("data-kind-icons") || "{}"); } catch (e) { icons = {}; }
    function paint(row, typed) {
      var k = row.querySelector("select.bell-kind");
      if (k) {
        row.classList.toggle("brk", k.value !== "period");
        var mark = row.querySelector(".bell-mark");
        if (mark && typed) mark.textContent = k.value === "period" ? "+" : (icons[k.value] || "");
      }
      var d = row.querySelector('.bell-del input[type="checkbox"]');
      if (d) row.classList.toggle("marked-delete", d.checked);
    }
    form.addEventListener("change", function (e) { var row = e.target.closest("tr"); if (row) paint(row, e.target.matches("select.bell-kind")); });
    // R63: minutes of each row, worked out from its times while they are typed
    var unit = form.getAttribute("data-t-min") || "min";
    function minutes(row) {
      var out = row.querySelector("[data-bell-mins]"), t = row.querySelectorAll('input[type="time"]');
      if (!out || t.length !== 2) return;
      var a = mins(t[0].value), b = mins(t[1].value);
      out.textContent = a !== null && b !== null && b > a ? (b - a) + " " + unit : "—";
    }
    Array.prototype.forEach.call(tbody.querySelectorAll("tr"), minutes);
    form.addEventListener("input", function (e) { var row = e.target.closest("tr"); if (row && e.target.type === "time") minutes(row); });
    form.addEventListener("change", function (e) { var row = e.target.closest("tr"); if (row && e.target.type === "time") minutes(row); });
    var add = form.querySelector("[data-bell-add]");
    if (!add || !tpl || !total) return;
    add.addEventListener("click", function () {
      var last = 0, length = 35, disp = null;
      Array.prototype.forEach.call(tbody.querySelectorAll("tr"), function (tr) {
        var times = tr.querySelectorAll('input[type="time"]'), a, b;
        if (times.length === 2) { a = mins(times[0].value); b = mins(times[1].value); }
        else {
          var cells = tr.querySelectorAll("td.num");
          if (cells.length === 2) { a = mins(cells[0].textContent.trim()); b = mins(cells[1].textContent.trim()); }
        }
        var kind = tr.querySelector("select.bell-kind");
        if (kind && kind.value === "dispersal" && times.length === 2 && a !== null) disp = { tr: tr, a: a, b: b, times: times };
        else if (!kind && tr.classList.contains("brk") && tr.getAttribute("data-kind") === "dispersal" && a !== null) disp = { a: a, b: b };
        if (b !== null && b !== undefined && b > last) {
          last = b;
          if (a !== null && a !== undefined && !(kind && kind.value !== "period") && !tr.classList.contains("brk")) length = b - a;
        }
      });
      var n = parseInt(total.value, 10) || 0;
      var html = tpl.innerHTML.replace(/__prefix__/g, String(n));
      var holder = document.createElement("tbody");
      holder.innerHTML = html;
      var row = holder.firstElementChild;
      var times = row.querySelectorAll('input[type="time"]');
      // R68: nothing comes after Dispersal — a new period goes just before it and Dispersal moves later
      var at = disp ? disp.a : last;
      if (times.length === 2 && at) { times[0].value = hhmm(at); times[1].value = hhmm(at + length); }
      var kindSel = row.querySelector("select.bell-kind");
      if (kindSel) kindSel.value = "period";
      if (disp && disp.tr) {
        disp.times[0].value = hhmm(disp.a + length); disp.times[1].value = hhmm(disp.b + length);
        minutes(disp.tr);
        tbody.insertBefore(row, disp.tr);
      } else tbody.appendChild(row);
      minutes(row);
      total.value = String(n + 1);
      var name = row.querySelector('input[type="text"], input:not([type])');
      if (name) name.focus();
    });
  })();

  // ---------- R60: a picker that changes the page as soon as it changes ----------
  Array.prototype.forEach.call(document.querySelectorAll("select[data-autosubmit]"), function (sel) {
    sel.addEventListener("change", function () {
      if (sel.name === "day") { var slot = sel.form.querySelector('select[name="slot"]'); if (slot) slot.disabled = true; }
      sel.form.submit();
    });
  });

  // ========== R58 (project lead, 11 Dec 2026): the office system, easier. Every page still works without this. ==========
  var body = document.body;
  var T = function (k) { return body.getAttribute("data-t-" + k) || ""; };
  var main = document.getElementById("content");

  // ---------- Section tabs sit under the page title; one back link only ----------
  (function tabsAndBack() {
    if (!main) return;
    var tabs = main.querySelector(":scope > .section-tabs");
    var auto = main.querySelector(":scope > [data-auto-back]");
    var manual = null;
    Array.prototype.some.call(main.querySelectorAll(":scope > p"), function (p) {
      var a = p.querySelector("a");
      if (a && /^\s*‹/.test(a.textContent) && p.textContent.trim().indexOf("‹") === 0) { manual = p; return true; }
      return false;
    });
    if (tabs) {
      var header = main.querySelector(":scope > .page-header") || main.querySelector(":scope > h1");
      if (header) {
        var after = header;
        if (header.tagName === "H1") { var n = header.nextElementSibling; while (n && n.matches("p.lede, p.muted")) { after = n; n = n.nextElementSibling; } }
        after.insertAdjacentElement("afterend", tabs);
      }
      if (manual) manual.hidden = true;
      if (auto) auto.remove();
      return;
    }
    if (manual) {
      manual.classList.add("back-row");
      if (auto) auto.remove();
    }
  })();

  // ---------- "Done" messages go away by themselves after a few seconds; errors stay ----------
  Array.prototype.forEach.call(document.querySelectorAll(".messages li.success, .messages li.info"), function (li) {
    setTimeout(function () {
      li.classList.add("fading");
      setTimeout(function () { li.remove(); }, 450);
    }, 6000);
  });

  // ---------- Filters: the list changes as you pick (no Show button); chips show what is applied ----------
  function textOf(field) {
    var label = field.id ? document.querySelector('label[for="' + field.id + '"]') : null;
    return label ? label.textContent.trim() : (field.getAttribute("aria-label") || "");
  }
  Array.prototype.forEach.call(document.querySelectorAll("main form"), function (form) {
    if ((form.getAttribute("method") || "get").toLowerCase() !== "get" || form.hasAttribute("data-no-auto") ||
        form.getAttribute("role") === "search" || form.closest("dialog")) return;
    var live = form.hasAttribute("data-live-search");
    var choices = form.querySelectorAll("select, input[type=date], input[type=checkbox], input[type=radio]");
    var texts = form.querySelectorAll("input[type=search], input[type=text], input[type=number], input:not([type])");
    if (!choices.length && !live) return;
    form.classList.add("auto-filter");
    if (!live) {
      Array.prototype.forEach.call(choices, function (c) {
        c.addEventListener("change", function () { send(form); });
      });
    }
    // The Show / Go button is only needed for typing without live search.
    if (live || !texts.length) {
      Array.prototype.forEach.call(form.querySelectorAll('button[type=submit], button:not([type]), input[type=submit]'), function (b) {
        if (!b.name) b.classList.add("auto-hide");
      });
    }
    if (!form.classList.contains("card")) return;

    // Chips for what is applied, with × to remove one, and "Clear all".
    var bar = document.createElement("div");
    bar.className = "filter-chips no-print";
    form.insertAdjacentElement("afterend", bar);
    var fields = Array.prototype.filter.call(form.querySelectorAll("select, input[type=search], input[type=text]"), function (f) { return f.name; });
    function applied() {
      return fields.filter(function (f) {
        if (f.tagName === "SELECT") return f.selectedIndex > 0;
        return f.value.trim() !== "";
      });
    }
    function draw() {
      bar.innerHTML = "";
      var on = applied();
      on.forEach(function (f) {
        var chip = document.createElement("button");
        chip.type = "button";
        chip.className = "filter-chip";
        chip.title = T("remove");
        var label = textOf(f);
        var value = f.tagName === "SELECT" ? f.options[f.selectedIndex].text : f.value.trim();
        chip.textContent = (label ? label + ": " : "") + value + " ";
        var x = document.createElement("span");
        x.setAttribute("aria-hidden", "true");
        x.textContent = "×";
        chip.appendChild(x);
        chip.addEventListener("click", function () {
          if (f.tagName === "SELECT") f.selectedIndex = 0; else f.value = "";
          if (live) { f.dispatchEvent(new Event(f.tagName === "SELECT" ? "change" : "input", { bubbles: true })); draw(); }
          else send(form);
        });
        bar.appendChild(chip);
      });
      if (on.length > 1) {
        var clear = document.createElement("a");
        clear.className = "clear-all";
        clear.href = form.getAttribute("action") || window.location.pathname;
        clear.textContent = T("clear");
        bar.appendChild(clear);
      }
      bar.hidden = !on.length;
      if (toggle) toggle.querySelector("span").textContent = T("filters") + (on.length ? " (" + on.length + ")" : "");
    }
    // On a phone, only the search box shows; the rest open with "Filters (2)".
    var toggle = null;
    var all = form.querySelectorAll(".field");
    if (all.length >= 3) {
      form.classList.add("can-fold", "folded");
      var search = form.querySelector("input[type=search]");
      if (search && search.closest(".field")) search.closest(".field").classList.add("keep");
      toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "button quiet sm filters-toggle";
      toggle.setAttribute("aria-expanded", "false");
      toggle.innerHTML = "<span></span> ▾";
      toggle.addEventListener("click", function () {
        var folded = form.classList.toggle("folded");
        toggle.setAttribute("aria-expanded", folded ? "false" : "true");
      });
      var grid = form.querySelector(".form-grid") || form.firstElementChild;
      grid.insertAdjacentElement("afterend", toggle);
    }
    draw();
    if (live) form.addEventListener("change", draw);
    if (live) form.addEventListener("input", function () { clearTimeout(form.chipTimer); form.chipTimer = setTimeout(draw, 350); });
  });

  // ---------- Wide tables: header and first column stay in view; a shadow shows there is more ----------
  function markWide() {
    Array.prototype.forEach.call(document.querySelectorAll(".table-wrap"), function (wrap) {
      var table = wrap.querySelector("table");
      if (!table) return;
      var wideNow = table.scrollWidth > wrap.clientWidth + 8;
      wrap.classList.toggle("is-wide", wideNow);
      if (wideNow && !wrap.hasAttribute("data-no-sticky") && !wrap.classList.contains("sticky-first")) {
        wrap.classList.add("sticky-first");
        // The first column that shows on screen (some columns only print) stays in place.
        var head = table.rows[0];
        var at = head ? Array.prototype.findIndex.call(head.cells, function (c) { return c.offsetParent !== null; }) : 0;
        Array.prototype.forEach.call(table.rows, function (row) {
          if (row.cells.length > at && row.cells.length === head.cells.length) row.cells[Math.max(at, 0)].classList.add("sticky-col");
        });
      }
      if (!wrap.wideBound) {
        wrap.wideBound = true;
        wrap.addEventListener("scroll", function () { wrap.classList.toggle("scrolled", Math.abs(wrap.scrollLeft) > 4); }, { passive: true });
      }
    });
  }
  markWide();
  window.addEventListener("resize", function () { clearTimeout(markWide.t); markWide.t = setTimeout(markWide, 200); });
  var liveTarget = document.getElementById("live-results");
  if (liveTarget && window.MutationObserver) new MutationObserver(markWide).observe(liveTarget, { childList: true });

  // ---------- Diary: one subject open at a time; the bar counts what is written ----------
  Array.prototype.forEach.call(document.querySelectorAll("form[data-diary-fold]"), function (form) {
    var subjects = Array.prototype.slice.call(form.querySelectorAll("fieldset.diary-subject"));
    var progress = form.querySelector(".diary-progress");
    function written(f) {
      return Array.prototype.some.call(f.querySelectorAll("textarea"), function (t) { return t.value.trim() !== ""; });
    }
    function paint() {
      var n = 0;
      subjects.forEach(function (f) {
        var w = written(f);
        if (w) n += 1;
        f.querySelector("[data-written]").hidden = !w;
        f.querySelector("[data-empty]").hidden = w;
        var b = f.querySelector("[data-open-subject]");
        b.textContent = w ? b.dataset.change : b.dataset.write;
        b.hidden = !f.classList.contains("folded");
        b.classList.toggle("quiet", w);
      });
      if (progress) {
        progress.textContent = progress.dataset.text.replace("{a}", n).replace("{b}", subjects.length);
        progress.hidden = false;
      }
    }
    function openOne(f) {
      subjects.forEach(function (g) {
        var open = g === f;
        g.classList.toggle("folded", !open);
        g.classList.toggle("open", open);
      });
      paint();
      var t = f.querySelector("textarea");
      if (t) t.focus();
    }
    subjects.forEach(function (f) {
      f.classList.add("folded");
      f.querySelector("[data-open-subject]").addEventListener("click", function () { openOne(f); });
      f.addEventListener("input", paint);
    });
    var firstEmpty = subjects.filter(function (f) { return !written(f); })[0];
    if (firstEmpty) { firstEmpty.classList.remove("folded"); firstEmpty.classList.add("open"); }
    paint();
  });

  // ---------- Lead (29 Dec 2026): the receipt attachment is asked only when a bank is chosen (not for Cash) ----------
  Array.prototype.forEach.call(document.querySelectorAll("[data-bank-only]"), function (box) {
    var form = box.closest("form");
    if (!form) return;
    var sync = function () {
      var picked = form.querySelector('input[name="pay_with"]:checked');
      box.hidden = !picked || picked.value === "cash";
    };
    form.addEventListener("change", function (e) { if (e.target.name === "pay_with") sync(); });
    sync();
  });

  // ---------- Long forms: Save stays in view; leaving with unsaved changes asks first ----------
  var dirty = false;
  Array.prototype.forEach.call(document.querySelectorAll("main form"), function (form) {
    if ((form.getAttribute("method") || "get").toLowerCase() !== "post" || form.hasAttribute("data-no-dirty")) return;
    if (form.hasAttribute("data-record-form")) {
      // Lead (29 Dec 2026): on the fee page ticks, the receipt tick, the date and how paid are not "unsaved work";
      // only a month's amounts typed in its row and not saved yet ask before leaving.
      var mark = function (e) { if (e.target.closest && e.target.closest(".fp-edit-boxes")) dirty = true; };
      form.addEventListener("input", mark);
      form.addEventListener("change", mark);
      form.addEventListener("submit", function () { dirty = false; });
      form.addEventListener("click", function (e) { if (e.target.closest && e.target.closest("[data-discard]")) dirty = false; });
      return;
    }
    var fields = Array.prototype.filter.call(form.elements, function (el) {
      return /^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName) && !/^(hidden|submit|button)$/.test(el.type);
    });
    if (fields.length >= 8) form.classList.add("long-form");
    if (fields.length < 4) return;
    form.addEventListener("input", function () { dirty = true; });
    form.addEventListener("change", function () { dirty = true; });
    form.addEventListener("submit", function () { dirty = false; });
  });
  window.addEventListener("beforeunload", function (event) {
    if (!dirty) return;
    event.preventDefault();
    event.returnValue = T("unsaved");
    return T("unsaved");
  });

  // ---------- Profile sections as real tabs: <nav class="tabs" data-tab-panels> with #links to parts of the page ----------
  Array.prototype.forEach.call(document.querySelectorAll("nav[data-tab-panels]"), function (nav) {
    var links = Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]'));
    var ids = links.map(function (a) { return a.getAttribute("href").slice(1); });
    var first = document.getElementById(ids[0]);
    if (!first || !first.parentNode) return;
    var panels = {}, current = null;
    Array.prototype.forEach.call(first.parentNode.children, function (el) {
      if (ids.indexOf(el.id) >= 0) current = el.id;
      if (current && el !== nav && !el.matches("script, dialog")) (panels[current] = panels[current] || []).push(el);
    });
    function show(id) {
      if (!panels[id]) id = ids[0];
      ids.forEach(function (k) { (panels[k] || []).forEach(function (el) { el.classList.toggle("tab-hidden", k !== id); }); });
      links.forEach(function (a) { a.setAttribute("aria-selected", a.getAttribute("href") === "#" + id ? "true" : "false"); });
    }
    nav.setAttribute("role", "tablist");
    links.forEach(function (a) {
      a.setAttribute("role", "tab");
      a.addEventListener("click", function (e) {
        e.preventDefault();
        var id = a.getAttribute("href").slice(1);
        show(id);
        try { history.replaceState(null, "", "#" + id); } catch (err) { /* old browser */ }
      });
    });
    show(window.location.hash.slice(1));
  });

  // ---------- An empty page's next step can open a folded form: <a href="#id" data-open-details> ----------
  document.addEventListener("click", function (event) {
    var link = event.target.closest("a[data-open-details]");
    if (!link) return;
    var target = document.getElementById(link.getAttribute("href").slice(1));
    if (target && target.tagName === "DETAILS") { target.open = true; }
  });

  // ---------- R59: a WhatsApp reminder button shows it was opened, so the next teacher is easy to find ----------
  document.addEventListener("click", function (event) {
    var b = event.target.closest("a.wa-button[data-sent-label]");
    if (b) setTimeout(function () { b.classList.add("quiet"); b.textContent = b.dataset.sentLabel; }, 300);
  });
})();

// ---------- R73: Timetable → Print & download — show the choices of the picked kind; count the pages ----------
(function () {
  var form = document.querySelector("[data-pd]");
  if (!form) return;
  var out = form.querySelector("[data-pd-count]");
  var buttons = form.querySelectorAll(".pd-go button");
  function kind() { return (form.querySelector('input[name="kind"]:checked') || {}).value || "class"; }
  function update() {
    var k = kind();
    form.querySelectorAll(".pd-which").forEach(function (f) {
      var on = f.getAttribute("data-for") === k;
      f.hidden = !on;
      f.disabled = !on;
    });
    var group = form.querySelector('.pd-which[data-for="' + k + '"]');
    var what = group.querySelector('input[name="what"]:checked');
    if (!what) { what = group.querySelector('input[name="what"]'); what.checked = true; }
    group.querySelectorAll(".pd-more").forEach(function (m) { m.hidden = !what || m.getAttribute("data-when") !== what.value; });
    var n = null;
    if (k === "grand") n = -1;
    else if (what.value === "class") { var o = group.querySelector("select option:checked"); n = o ? +o.getAttribute("data-count") : 0; }
    else if (what.value === "sections" || what.value === "picked") n = group.querySelectorAll('.pd-chips input:checked').length;
    else n = +(what.getAttribute("data-count") || 0);
    var text = n === -1 ? out.getAttribute("data-grand") : n === 0 ? out.getAttribute("data-none")
      : n === 1 ? out.getAttribute("data-one") : out.getAttribute("data-many").replace("%(n)s", n);
    out.textContent = text;
    out.classList.toggle("none", n === 0);
    buttons.forEach(function (b) { b.disabled = n === 0; });
  }
  form.addEventListener("change", update);
  form.querySelectorAll("[data-pd-all], [data-pd-none]").forEach(function (b) {
    b.addEventListener("click", function () {
      var all = b.hasAttribute("data-pd-all");
      b.closest(".pd-more").querySelectorAll(".pd-chip:not([hidden]) input").forEach(function (c) { c.checked = all; });
      update();
    });
  });
  var search = form.querySelector("[data-pd-search]");
  if (search) search.addEventListener("input", function () {
    var q = search.value.trim().toLowerCase();
    search.closest(".pd-more").querySelectorAll(".pd-chip").forEach(function (c) { c.hidden = q && c.textContent.toLowerCase().indexOf(q) < 0; });
  });
  update();
})();

// ---------- R73: tick classes or teachers in the lists → a bar "3 selected — Print · PDF · Excel" ----------
(function () {
  document.querySelectorAll("form[data-pick-bar]").forEach(function (bar) {
    var boxes = document.querySelectorAll('input[form="' + bar.id + '"]');
    var all = document.querySelector('[data-pick-all="' + bar.id + '"]');
    function update() {
      var n = 0;
      boxes.forEach(function (b) { if (b.checked) n++; });
      bar.querySelector("[data-pick-n]").textContent = String(n);
      bar.hidden = n === 0;
      if (all) { all.checked = n > 0 && n === boxes.length; all.indeterminate = n > 0 && n < boxes.length; }
    }
    boxes.forEach(function (b) { b.addEventListener("change", update); });
    if (all) all.addEventListener("change", function () { boxes.forEach(function (b) { b.checked = all.checked; }); update(); });
    bar.querySelector("[data-pick-clear]").addEventListener("click", function () { boxes.forEach(function (b) { b.checked = false; }); update(); });
    update();
  });
  // ---------- R76-1: type a name to narrow a list: [data-name-filter] with an input and items carrying data-name ----------
  Array.prototype.forEach.call(document.querySelectorAll("[data-name-filter]"), function (box) {
    var input = box.querySelector("[data-name-filter-input]");
    var none = box.querySelector("[data-name-filter-none]");
    if (!input) return;
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase(), shown = 0;
      box.querySelectorAll("[data-name]").forEach(function (li) {
        var hit = !q || li.getAttribute("data-name").indexOf(q) !== -1;
        li.hidden = !hit;
        if (hit) shown++;
      });
      box.querySelectorAll(".who-level").forEach(function (g) {
        g.hidden = !g.querySelector("[data-name]:not([hidden])");
      });
      if (none) none.hidden = shown > 0;
    });
  });
})();

/* Round 92: order the dashboard's "Classes today" tiles (registers still to take / lowest % / by class). */
(function () {
  var list = document.querySelector("[data-tiles]");
  if (!list) return;
  var buttons = document.querySelectorAll("[data-tile-sort]");
  function num(el, key) { return parseFloat(el.getAttribute("data-" + key)) || 0; }
  var keys = {
    waiting: function (a, b) { return (num(a, "rate") >= 0) - (num(b, "rate") >= 0) || num(a, "order") - num(b, "order"); },
    rate: function (a, b) {
      var ra = num(a, "rate"), rb = num(b, "rate");
      if ((ra < 0) !== (rb < 0)) return ra < 0 ? 1 : -1;  // registers not taken go last here
      return ra - rb || num(a, "order") - num(b, "order");
    },
    "class": function (a, b) { return num(a, "order") - num(b, "order"); }
  };
  Array.prototype.forEach.call(buttons, function (button) {
    button.addEventListener("click", function () {
      var tiles = Array.prototype.slice.call(list.children);
      tiles.sort(keys[button.getAttribute("data-tile-sort")]);
      tiles.forEach(function (t) { list.appendChild(t); });
      list.scrollTop = 0;
      Array.prototype.forEach.call(buttons, function (b) { b.setAttribute("aria-pressed", b === button ? "true" : "false"); });
    });
  });
})();
