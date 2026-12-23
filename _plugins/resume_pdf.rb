# frozen_string_literal: true

module ResumePDF
  OUTPUTS = %w[
    output/pdf/minsang-kim-resume.pdf
    output/pdf/minsang-kim-resume-en.pdf
    output/pdf/minsang-kim-portfolio.pdf
    output/pdf/minsang-kim-portfolio-en.pdf
    output/pdf/minsang-kim-combined.pdf
    output/pdf/minsang-kim-combined-en.pdf
  ].freeze

  # jekyll-watch 2.2 excludes _config.yml, which holds the resume itself.
  # Keep its single, serialized rebuild loop for both content and theme edits.
  module WatchResume
    private

    def config_files(options)
      super - [Jekyll.sanitized_path(options["source"], "_config.yml")]
    end
  end

  def self.watch_resume?(site)
    site.config["watch"] && site.config["config"].to_s.empty?
  end

  Jekyll::Hooks.register :site, :after_init do |site|
    next unless site.config["resume_pdf"]

    # The source copies are fallbacks for static hosts without plugin support.
    # Don't copy them over live downloads or watch our own writes.
    # Also ignore the default build tree when serving another destination.
    site.exclude.concat(OUTPUTS) << "_site"
    site.keep_files.concat(OUTPUTS)
    if watch_resume?(site)
      require "jekyll-watch"
      Jekyll::Watcher.singleton_class.prepend(WatchResume)
    end
  end

  Jekyll::Hooks.register :site, :after_reset do |site|
    next unless site.config["resume_pdf"] && watch_resume?(site)

    # Refresh presentation fields only. CLI URLs, destination and server settings stay intact.
    config = site.config.read_config_file(site.in_source_dir("_config.yml"))
    fields = %w[name title lang email phone website darkmode about_title about_profile_image
                about_content content additional_links footer_show_references]
    fields.concat((site.config.keys | config.keys).grep(/_username\z/))
    fields.each { |key| site.config[key] = config[key] }
    site.regenerator.force(site.in_source_dir("index.md"))
    site.regenerator.force(site.in_source_dir("en", "index.md"))
    site.regenerator.force(site.in_source_dir("portfolio", "index.html"))
    site.regenerator.force(site.in_source_dir("en", "portfolio", "index.html"))
  end

  Jekyll::Hooks.register :site, :post_write do |site|
    next unless site.config["resume_pdf"]

    Jekyll.logger.info "PDF:", "Rendering #{OUTPUTS.join(', ')}"
    script = site.in_source_dir("scripts", "build_resume_pdf.py")
    python = site.in_source_dir(".venv", "bin", "python3")
    python = "python3" unless File.executable?(python)
    args = [python, script, "--site", site.dest, "--baseurl", site.baseurl.to_s]
    if site.config["serving"]
      # Jekyll serve replaces site.url with the preview server's origin.
      public_url = site.config.safe_load_file(site.in_source_dir("_config.yml")).fetch("url")
      args.concat(["--public-url", public_url])
    end
    unless system(*args)
      raise Jekyll::Errors::FatalException, "PDF generation failed. Check Playwright, Chromium and pypdf."
    end
  end
end
