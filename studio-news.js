export const qualityStatement={
 path:'/news/official-statement-software-quality/',
 title:'Official Statement Regarding Quality of Our Software',
 date:'2026-12-31',
 introduction:'At Spacefarer Games, we are aware of public discussions concerning our studio, our development practices and certain published titles, including Nocto and the Ray of Light. We take concerns about intellectual property and software quality seriously. We are reviewing the matters raised and the relevant information available to us.',
 sections:[
  {title:'1. Third-Party Contributions, Intellectual Property and Review',paragraphs:[
   'We respect the intellectual property rights of other creators. Our development workflows have included external contractors and outsourcing partners. Our review includes relevant development records, third-party contributions and applicable licences.',
   'External contractors and outsourcing partners are responsible for supplying work they are entitled to provide, identifying any third-party material and observing applicable licence terms and contractual obligations. We expect supporting provenance and licensing information for their deliverables.',
   'If a deliverable is found not to meet those requirements, we will address that with the relevant contributor and consider appropriate steps based on verified facts and applicable agreements.',
   'We are not in a position to provide conclusions about individual allegations at this stage. We do not intend to speculate about their cause or outcome, or attribute responsibility to any individual or organisation before the relevant facts have been assessed.',
   'Where a concern is substantiated, we will consider appropriate steps in light of the findings, applicable obligations and discussions with relevant parties, including rights holders and platform partners where appropriate.'
  ],points:[
   'Rights holders or others with relevant information can contact info@spacefarergames.com. Please identify the title, the specific material concerned and the basis of the concern, with supporting information where available.'
  ]},
  {title:'2. Software Quality and Player Support',paragraphs:[
   'We have received feedback about performance, stability and other aspects of certain releases, including Nocto and the Ray of Light. We are assessing that feedback alongside reported technical issues.',
   'Confirmed fixes and release information will be communicated through our official news page and the relevant storefront patch notes. Availability and timing may vary by platform.',
   'Players experiencing an issue can contact our support team with the game title, platform, version and a description of the problem. Players seeking a refund should consult the relevant storefront’s refund process and their applicable consumer rights.'
  ]},
  {title:'3. Further Information',paragraphs:[
   'We will share further information when there are verified findings or developments that are appropriate to make public. This statement reflects our current position and may be updated as the review progresses.',
   'We thank our players and industry partners for their patience and continued feedback.'
  ]}
 ]
};

export function createStudioNews({esc,eyebrow,date}){
 const s=qualityStatement;
 const byline=()=>`<p class="statement-byline">Spacefarer Games <span aria-hidden="true">·</span> <time datetime="${s.date}">${date(s.date+'T12:00:00Z')}</time></p>`;
 function feature(){return `<section class="showcase-section official-statement-feature" id="official-statements">${eyebrow('Official studio statement')}<h2><a href="${s.path}">${esc(s.title)}</a></h2>${byline()}<p class="statement-introduction">${esc(s.introduction)}</p><a class="btn" href="${s.path}">Read the full statement <span>→</span></a></section>`;}
 function article(){return `<article class="statement-article"><a class="text-link statement-back" href="/news/">← All news</a>${eyebrow('Official studio statement')}<h1>${esc(s.title)}</h1>${byline()}<div class="statement-body"><p>${esc(s.introduction)}</p>${s.sections.map(section=>`<section><h2>${esc(section.title)}</h2>${section.paragraphs.map(p=>`<p>${esc(p)}</p>`).join('')}${section.points?.length?`<ul>${section.points.map(p=>`<li>${esc(p)}</li>`).join('')}</ul>`:''}</section>`).join('')}</div><div class="statement-footer"><a class="btn" href="/news/">News & game updates →</a><a class="text-link" href="/faq-page/">Contact & support →</a></div></article>`;}
 return {feature,article};
}
