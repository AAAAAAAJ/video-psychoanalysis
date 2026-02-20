(function () {
  function setSingleFile(file) {
    var input = document.getElementById("single-image-input");
    if (!input || !file) return;
    var dt = new DataTransfer();
    dt.items.add(file);
    input.files = dt.files;
    renderPreview(file);
  }

  function renderPreview(file) {
    var wrap = document.getElementById("single-preview-wrap");
    var img = document.getElementById("single-preview-img");
    var name = document.getElementById("single-preview-name");
    if (!wrap || !img || !name || !file) return;

    var url = URL.createObjectURL(file);
    img.src = url;
    name.textContent = file.name + " (" + Math.round(file.size / 1024) + " KB)";
    wrap.classList.add("show");
  }

  function bindSingleInput() {
    var input = document.getElementById("single-image-input");
    if (!input) return;
    input.addEventListener("change", function () {
      var file = input.files && input.files[0];
      if (file) renderPreview(file);
    });
  }

  function bindDropzone() {
    var zone = document.getElementById("single-dropzone");
    if (!zone) return;

    ["dragenter", "dragover"].forEach(function (ev) {
      zone.addEventListener(ev, function (e) {
        e.preventDefault();
        e.stopPropagation();
        zone.classList.add("active");
      });
    });

    ["dragleave", "drop"].forEach(function (ev) {
      zone.addEventListener(ev, function (e) {
        e.preventDefault();
        e.stopPropagation();
        zone.classList.remove("active");
      });
    });

    zone.addEventListener("drop", function (e) {
      var files = e.dataTransfer && e.dataTransfer.files;
      if (!files || !files.length) return;
      setSingleFile(files[0]);
    });
  }

  function bindPaste() {
    document.addEventListener("paste", function (e) {
      var items = e.clipboardData && e.clipboardData.items;
      if (!items) return;
      for (var i = 0; i < items.length; i += 1) {
        var item = items[i];
        if (item.type && item.type.indexOf("image/") === 0) {
          var blob = item.getAsFile();
          if (!blob) continue;
          var file = new File([blob], "clipboard-screenshot.png", { type: blob.type || "image/png" });
          setSingleFile(file);
          var tip = document.getElementById("paste-tip");
          if (tip) tip.textContent = "已从剪贴板读取截图，点击“开始分析”即可。";
          break;
        }
      }
    });
  }

  function bindBatchInput() {
    var input = document.getElementById("batch-images-input");
    var info = document.getElementById("batch-files-info");
    if (!input || !info) return;
    input.addEventListener("change", function () {
      var count = input.files ? input.files.length : 0;
      info.textContent = count ? "已选择 " + count + " 张图片" : "未选择图片";
    });
  }

  function bindSubmitFeedback() {
    var singleForm = document.getElementById("single-form");
    var singleInput = document.getElementById("single-image-input");
    var singleBtn = document.getElementById("single-submit-btn");
    var singleStatus = document.getElementById("single-submit-status");
    if (singleForm && singleInput && singleBtn && singleStatus) {
      singleForm.addEventListener("submit", function (e) {
        if (!singleInput.files || !singleInput.files.length) {
          e.preventDefault();
          singleStatus.textContent = "请先上传或粘贴一张截图。";
          return;
        }
        singleBtn.disabled = true;
        singleBtn.textContent = "分析中...";
        singleStatus.textContent = "正在识别截图内容，请稍候。";
      });
    }

    var batchForm = document.getElementById("batch-form");
    var batchInput = document.getElementById("batch-images-input");
    var batchBtn = document.getElementById("batch-submit-btn");
    var batchStatus = document.getElementById("batch-submit-status");
    if (batchForm && batchInput && batchBtn && batchStatus) {
      batchForm.addEventListener("submit", function (e) {
        if (!batchInput.files || !batchInput.files.length) {
          e.preventDefault();
          batchStatus.textContent = "请先选择至少一张图片。";
          return;
        }
        batchBtn.disabled = true;
        batchBtn.textContent = "批量处理中...";
        batchStatus.textContent = "正在逐张分析，请稍候。";
      });
    }
  }

  bindSingleInput();
  bindDropzone();
  bindPaste();
  bindBatchInput();
  bindSubmitFeedback();
})();
