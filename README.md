# modern-resume-theme [![Gem Version](https://badge.fury.io/rb/modern-resume-theme.svg)](https://badge.fury.io/rb/modern-resume-theme) ![CI workflow](https://github.com/sproogen/modern-resume-theme/workflows/CI%20workflow/badge.svg?branch=master)

<!-- repository-guide:start -->
## 저장소 안내

tony9402의 [한국어 이력서](https://tony9402.github.io/resume/), [영문 이력서](https://tony9402.github.io/resume/en/), [한국어 포트폴리오](https://tony9402.github.io/resume/portfolio/), [영문 포트폴리오](https://tony9402.github.io/resume/en/portfolio/)를 관리하는 Jekyll 저장소입니다. `modern-resume-theme`를 기반으로 합니다.

| 경로 | 내용 |
| --- | --- |
| [_config.yml](_config.yml) | 한국어 이력서 원고, 공통 연락처와 사이트 설정 |
| [_data/resume_en.yml](_data/resume_en.yml) | 영문 이력서 원고 |
| [_data/portfolio.yml](_data/portfolio.yml) | 한국어 포트폴리오 원고와 두 언어의 공통 사례 순서·연도·출처 |
| [_data/portfolio_en.yml](_data/portfolio_en.yml) | 영문 포트폴리오 원고와 도표 문구 |
| [portfolio/](portfolio/), [en/portfolio/](en/portfolio/) | 한국어·영문 포트폴리오 페이지 |
| [output/pdf/](output/pdf/) | 한국어·영문 이력서, 포트폴리오, 통합 PDF |
| [index.md](index.md), [en/index.md](en/index.md) | 한국어·영문 이력서 페이지 |
| [_layouts/](_layouts/) | 페이지 레이아웃 |
| [_includes/](_includes/) | 화면 구성 요소 |
| [assets/](assets/) | 스타일과 클라이언트 스크립트 |
| [LICENSE](LICENSE) | 원본 테마의 라이선스 |

원고를 수정한 뒤 `bundle exec jekyll build`로 웹페이지와 PDF 6개를 생성합니다. [로컬 빌드 안내](#running-locally)에 설치 방법과 미리보기 명령이 있습니다.

GitHub Pages는 `main` 브랜치 루트에서 사이트를 빌드합니다. 원고와 템플릿, 빌드 스크립트, `output/pdf/`의 공개용 PDF 6개를 함께 커밋합니다. `_site/`, 로컬 환경 설정, 분석 자료와 증빙 원본은 제외합니다.

목적과 구현 범위, 구성 분석은 [Explain.md](Explain.md)를 참고하세요.

<!-- repository-guide:end -->

*A modern simple static resume template and theme. Powered by Jekyll and GitHub pages.*  
*Host your own resume on GitHub for **free!***

[View Demo](https://sproogen.github.io/modern-resume-theme/)

----

## Announcements

 - **Nov 2020** - Content configuration version 2 released. Added a new more configurable way of adding data to the resume. Add as many content sections as you like in what ever order you want. Currently just *text* and *list* but future categories coming soon.
Full backwards compatibilty with version 1 remains and the documentation for version 1 can be found [here (Version 1 Readme)](https://github.com/sproogen/modern-resume-theme/blob/1.x/README.md).

 - **Dec 2019** - Now includes **Dark Mode**

----

![img](screenshot.png)

Thank you for checking out my resume theme / template. If you have any feedback or suggestions for things I can add please let me know by by raising an [issue](https://github.com/sproogen/modern-resume-theme/issues/new/choose), I'm always happy to help.

I always enjoy seeing how people are using my creations and if you would like to say thanks feel free to [buy me a coffee (buymeacoffee.com/vJ6HfLu)](https://buymeacoff.ee/vJ6HfLu).

If you would like to see how I am using this then you can view my resume [here (jameswgrant.co.uk)](http://www.jameswgrant.co.uk/) and find the code [here (sproogen/jameswgrant)](https://github.com/sproogen/jameswgrant), hopefully this might help you.

You can view the project [roadmap here](https://github.com/sproogen/modern-resume-theme/projects/1).

----

## Installation & setup guide
This template is designed to be hosted using GitHub pages and so that's what these instructions will cover. If you plan on hosting it seperately then there might be some extra steps that we wont cover.

Before starting it might be useful to familiarise yourself with [Jekyll](https://jekyllrb.com/docs/home/), [Markdown](https://www.markdownguide.org/getting-started) and [GitHub pages](https://pages.github.com/).

### Step 1 - GitHub
Start by creating an account on [GitHub](https://github.com/join)

### Step 2 - Create Repository
Create a repository on GitHub to hold your files and host your resume. You can find out how to do that [here](https://pages.github.com/)

### Step 3 - Download Resume Template
Download and extract the following zip into the git repository you have just created. [resume-template.zip](https://github.com/sproogen/modern-resume-theme/archive/gh-pages.zip)

### Step 4 - Push it
Commit and push the resume template to github
```
$ git add --all
$ git commit -m "Initial resume setup"
$ git push -u origin master
```
### Step 5 - See it
You should now be able to see the demo resume template using this theme at `[your-username].github.io`

----

## Usage

So now you will be able to see the demo template at your github URL. You can can edit the yml files and replace the demo content with your own. Hopefully it will be fairly simple to work out where all the content goes, but here is a quick overview.

### `_config.yml`
This will contain all the of the main configuration for your resume such as your name, email, social media links and about me content. It also contains all the content for your resume.  
A full example of the _config.yml can be found [here](https://github.com/sproogen/modern-resume-theme/blob/master/_config.yml)

#### Content
The main content for you resume will all come under the content property in the `_config.yml` file. This can be quite complex and a good understanding on [YAML](https://docs.ansible.com/ansible/latest/reference_appendices/YAMLSyntax.html) will be helpful here.

Content will contain an array of sections, there are currently 2 types of layouts for content sections, text and list.

**text** is a basic layout that contains markdown content.  
**list** is a the standard layout that is used for things like *Education* and *Experience*.

Below is a the full list of content options.
```
content:
  - title: Section Name
    layout: list (options: list, text)
    content:
      - layout: left (options: left, right, top, top-right, top-middle)(default: left)
        title: Name of item (eg. Company or Project name)
        sub_title: Sub title (eg. Qualification or Job title)(optional)
        caption: Item caption (eg. Employment or course dates)(optional)
        link: Web link (eg. https://sproogen.github.io/modern-resume-theme)(optional)
        link_text: Text for link (optional: without this link will show URL as link text)
        additional_links: (optional)
          - title: Link name
            icon: Font Awesome brand icon name (eg. fab fa-twitter) (https://fontawesome.com/icons?d=gallery&s=brands&m=free)
            url: Link url (eg. https://google.com)
        quote: >
          Short overview or quote for the item
        description: | # this will include new lines to allow paragraphs
          Main content area for the list item.
  - title: Section Name
    layout: text (options: list, text)
    content: | # this will include new lines to allow paragraphs
      This is where you can write a little more about yourself. You could title this section **Interests** and include some of your other interests.

      Or you could title it **Skills** and write a bit more about things that make you more desirable, like *leadership* or *teamwork*
```

***Note:** The description or content areas (fields starting with `| #`) use markdown, this means that you have the ability to format the section in many different ways and add things such as images, code & syntax highlighting and tables. You can find a good [Markdown cheatsheet here](https://github.com/adam-p/markdown-here/wiki/Markdown-Cheatsheet)*

#### Additional links
If you would like to add more than the predefined social links in the config file, then you can use the `additional_links` field to add as many additional links with urls and font awesome icons as you wish.

#### Dark Mode
Dark mode is configured via `_config.yml`  
```
darkmode: true (options: true, false, never)
```
When dark mode is `true` the site will show the dark theme for everyone  
When dark mode is `false` the site will not show the dark theme, but it will still respect the users device preferences  
When dark mode is `never` the site will never be shown in the dark theme

#### Heading Anchors
You can link to section titles using a Markdown anchor link, e.g.: `[About me](#about-me)`. The link after the `#` is the slug version of the title.

### `assets/main.scss`
Add any css changes or additions you want to make here after the line `@import 'modern-resume-theme';`

----

## Running locally

From the repository root, install the Ruby dependencies and the PDF tools once.
The Jekyll plugin uses `.venv/bin/python3` when present and otherwise runs
`python3` from your current environment.

```sh
bundle config set --local path vendor/bundle
bundle install
python3 -m venv .venv
.venv/bin/python3 -m pip install 'playwright>=1.42' 'pypdf>=6,<7'
.venv/bin/python3 -m playwright install chromium
```

Run `bundle exec jekyll serve` to preview both languages.

| Language | CV | Portfolio |
| --- | --- | --- |
| 한국어 | [이력서](http://127.0.0.1:4000/resume/) | [포트폴리오](http://127.0.0.1:4000/resume/portfolio/) |
| English | [CV](http://127.0.0.1:4000/resume/en/) | [Portfolio](http://127.0.0.1:4000/resume/en/portfolio/) |

Use the globe menu in the header to switch languages. The portfolio keeps
the current case in view. Each page offers an individual PDF and a combined
PDF in the selected language. The combined file starts with the CV and
retains the original page numbers for both sections. Links between sections,
case links in the CV and the portfolio contents also work offline.

Edit the Korean CV in `_config.yml` and the English CV in `_data/resume_en.yml`.
Both CVs share the contact details and profile photo in `_config.yml`.
The portfolio uses `_data/portfolio.yml` for Korean and `_data/portfolio_en.yml`
for English. Update the copy in both languages. Each Korean case's `figure`
key selects the matching English case and diagram. Keep case numbers stable
because both CVs link to them.

Each case should fit on one A4 page. The shared diagrams live in
`_includes/portfolio/`. Saving content rebuilds all four pages and six PDFs.
Wait for the rebuild to finish, then refresh the browser. Restart the server
after changing build settings, plugins or the base URL.

For a one-time build, run `bundle exec jekyll build`. The local post-write hook
uses Chromium to print all four pages and pypdf to merge each language's pair.
It saves these files in both the project root and the Jekyll destination.

| Document | Korean | English |
| --- | --- | --- |
| CV | `output/pdf/minsang-kim-resume.pdf` | `output/pdf/minsang-kim-resume-en.pdf` |
| Portfolio | `output/pdf/minsang-kim-portfolio.pdf` | `output/pdf/minsang-kim-portfolio-en.pdf` |
| Combined | `output/pdf/minsang-kim-combined.pdf` | `output/pdf/minsang-kim-combined-en.pdf` |

The individual PDFs link to the web CV or portfolio in the same language.
During `jekyll serve`, individual PDFs from the preview link to the running
server. For sharing, use the copies in the project's `output/pdf/` directory.
They link to the public site configured in `_config.yml` and require the
corresponding pages to be deployed there. A normal `jekyll build` uses
public links in both locations.

A build with `--safe` only copies the last generated PDFs. Run a normal local
build first if the host disables plugins.

----

## Contributing

Bug reports and pull requests are welcome on GitHub at https://github.com/sproogen/modern-resume-theme. You can view our full guide to contributing [here](https://github.com/sproogen/modern-resume-theme/blob/master/CONTRIBUTING.md)
This project is intended to be a safe, welcoming space for collaboration, and contributors are expected to adhere to the [Contributor Covenant](http://contributor-covenant.org) code of conduct.

----

## Development

### Locally

Follow [Running locally](#running-locally) to preview changes and regenerate all six PDFs.

### Docker

If you have docker installed you can simply run `docker-compose up` to launch the site in a container, it will then be hosted at `http://localhost:4000`

----

## License

The theme is available as open source under the terms of the [MIT License](https://opensource.org/licenses/MIT).
