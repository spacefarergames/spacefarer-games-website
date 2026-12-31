export function createShowcasePages(ctx) {
  const {esc,image,eyebrow,ext,date,official}=ctx;
  const unique=items=>[...new Set(items.filter(Boolean))];
  const sectionTitle=(small,title)=>`<div class="showcase-section-heading">${eyebrow(small)}<h2>${esc(title)}</h2></div>`;
  function actionHTML(action,className='btn purchase-primary') {
    if(!action)return '';
    return action.url.startsWith('#')?`<a href="${action.url}" class="${className}">${esc(action.label)} <span>↓</span></a>`:ext(action.url,action.label,className);
  }
  function hero({title,kicker,summary,background,poster,wide=false,action,secondary,facts=[],back='/games-landing/',backLabel='All games'}) {
    return `<section class="product-hero">${image(background,'','product-ambient',true)}<div class="product-hero-inner"><a href="${back}" class="product-back">← ${esc(backLabel)}</a><div class="product-hero-grid"><div class="product-hero-copy">${eyebrow(kicker)}<h1>${esc(title)}</h1><p class="product-summary">${esc(summary||'')}</p><div class="product-actions">${actionHTML(action)}${secondary?`<a href="${secondary.url}" class="btn product-secondary">${esc(secondary.label)} <span>↓</span></a>`:''}</div><dl class="product-facts">${facts.filter(f=>f[1]).map(([label,value])=>`<div><dt>${esc(label)}</dt><dd>${esc(value)}</dd></div>`).join('')}</dl></div>${poster?`<button class="product-poster ${wide?'product-poster-wide':''}" data-lightbox="${esc(poster)}" aria-label="View full ${esc(title)} artwork">${image(poster,title+' full official artwork','',true)}<span>View full artwork ⤢</span></button>`:`<div class="project-word-art"><img src="${official('retro-logo.png')}" alt="Spacefarer Retro Remasters" width="80" height="80"><strong>${esc(title)}</strong></div>`}</div></div></section>`;
  }
  function navigation(action,project=false) {
    return `<nav class="showcase-nav" aria-label="Page sections"><div><a href="#overview">Overview</a><a href="#screenshots">Screenshots & artwork</a><a href="#requirements">Requirements</a>${!project?'<a href="#game-news">Updates & patches</a>':''}${project?'<a href="#latest-release">Latest release</a>':''}</div>${actionHTML(action,'btn compact-buy')}</nav>`;
  }
  function screenshotGallery(urls,title) {
    const pictures=unique(urls);
    if(!pictures.length)return `<section class="showcase-section" id="screenshots">${sectionTitle('The project','Artwork & screenshots')}<p>Follow the project for its next artwork and development previews.</p></section>`;
    return `<section class="showcase-section screenshot-showcase" id="screenshots">${sectionTitle('See the adventure','A world worth a closer look.')}<div class="showcase-gallery" data-screen-gallery><button class="showcase-stage" data-lightbox="${esc(pictures[0])}" aria-label="Enlarge ${esc(title)} screenshot">${image(pictures[0],title+' artwork or screenshot 1')}<span class="stage-expand">View full screen ⤢</span></button><div class="screen-controls"><div><span class="screen-label">${esc(title)}</span><span class="screen-position" data-screen-position>01 / ${String(pictures.length).padStart(2,'0')}</span></div><div><button data-screen-step="-1" aria-label="Previous screenshot">←</button><button data-screen-step="1" aria-label="Next screenshot">→</button></div></div><div class="gallery filmstrip" role="group" aria-label="Choose a screenshot">${pictures.map((url,index)=>`<button data-screen="${index}" data-screen-url="${esc(url)}" aria-label="Show screenshot ${index+1}" aria-pressed="${index===0}">${image(url,title+' screenshot '+(index+1))}</button>`).join('')}</div></div></section>`;
  }
  function parseSpecifications(html) {
    if(typeof html!=='string'||!html.trim())return [];
    const doc=new DOMParser().parseFromString(ctx.sanitize(html),'text/html');
    const items=[...doc.querySelectorAll('li')];
    if(!items.length){const text=doc.body.textContent.trim();return text?[['Notes',text]]:[];}
    return items.map(item=>{
      const strong=item.querySelector('strong'),label=strong?.textContent.replace(/:$/,'').trim();
      if(strong)strong.remove();
      return [label||'Compatibility',item.textContent.trim()];
    }).filter(([,value])=>value);
  }
  function specificationsCard(title,html) {
    const rows=parseSpecifications(html);
    return `<section class="specification-card"><h3>${esc(title)}</h3>${rows.length?`<dl>${rows.map(([label,value])=>`<div><dt>${esc(label)}</dt><dd>${esc(value)}</dd></div>`).join('')}</dl>`:'<p>The publisher has not supplied a separate specification for this tier. Check the current store listing for compatibility details.</p>'}</section>`;
  }
  function gameRequirements(game) {
    const record=ctx.store[game.id]||{};
    const platforms=[['Windows','pc_requirements'],['macOS','mac_requirements'],['Linux','linux_requirements']].filter(([,key])=>record[key]?.minimum||record[key]?.recommended);
    return `<section class="showcase-section requirements-section" id="requirements">${sectionTitle('Ready for your next adventure?','System requirements.')}<p class="section-intro">Published PC specifications from the official game listing. Console editions have their own store requirements.</p>${platforms.length?`<div class="requirements-tabs" role="tablist" aria-label="Operating system">${platforms.map(([name],index)=>`<button role="tab" id="spec-tab-${index}" aria-controls="spec-panel-${index}" aria-selected="${index===0}" data-spec-tab="${index}">${name}</button>`).join('')}</div>${platforms.map(([name,key],index)=>`<div class="requirements-platform-panel" role="tabpanel" id="spec-panel-${index}" aria-labelledby="spec-tab-${index}" data-spec-panel="${index}" ${index?'hidden':''}>${specificationsCard('Minimum',record[key].minimum)}${specificationsCard('Recommended',record[key].recommended)}</div>`).join('')}`:'<div class="specification-card"><h3>Compatibility information</h3><p>The publisher has not supplied a complete hardware specification for this listing. Check the official store before buying.</p></div>'}<p class="requirements-source">${ext('https://store.steampowered.com/app/'+game.id+'/#app_details','Check the current Steam requirements')}</p></section>`;
  }
  function gameLinks(game,path) {
    return [...new Map((ctx.page(path)?.links||[]).map(link=>({...link,url:ctx.normalizeURL(link.url)})).filter(link=>link.url&&!link.url.startsWith('/')&&!/youtube|youtu.be|vimeo|steampowered|linkfilter/i.test(link.url)).map(link=>[link.url,link])).values()];
  }
  function game(game,path) {
    const record=ctx.store[game.id]||{},buy={label:record.release_date?.coming_soon?'Wishlist on Steam':record.is_free?'Play on Steam':'Buy on Steam',url:'https://store.steampowered.com/app/'+game.id+'/'};
    const screenshots=ctx.storeImages(game).filter(url=>/-(?:[5-9]|10)\.jpg$/.test(url));
    const extras=(game.images||[]).filter(name=>game.id!==3241020||!['georgie-portrait.png','georgie-wide.png'].includes(name)).map(official);
    const pictures=[...screenshots,...extras,...ctx.oldImages(ctx.page(path)||ctx.page(game.path))];
    const links=gameLinks(game,path);
    return hero({title:game.title,kicker:game.category+' · Spacefarer Games',summary:record.short_description,background:ctx.hero(game),poster:ctx.cover(game),action:buy,secondary:{url:'#screenshots',label:'Explore the world'},facts:[['Release',record.release_date?.date],['Genre',game.category],['Platforms',game.platform]]})+navigation(buy)+`<section class="showcase-section game-overview" id="overview"><div class="showcase-overview-grid"><article class="showcase-story article">${sectionTitle('Your adventure begins here','About the game.')}<div class="game-description">${record.detailed_description||ctx.blocks(ctx.page(path)?.blocks)}</div></article><aside class="game-edition-card"><div class="edition-art">${image(ctx.cover(game),game.title+' official Steam box art')}</div><div class="edition-copy"><small>THE COMPLETE ADVENTURE</small><h3>${esc(game.title)}</h3><dl><div><dt>Developer</dt><dd>${esc((record.developers||['Spacefarer']).join(', '))}</dd></div><div><dt>Publisher</dt><dd>${esc((record.publishers||['Spacefarer']).join(', '))}</dd></div><div><dt>Release date</dt><dd>${esc(record.release_date?.date||'See storefront')}</dd></div></dl>${actionHTML(buy)}${links.slice(0,3).map(link=>ext(link.url,link.text,'edition-store-link')).join('')}<p>See current pricing and availability on your preferred storefront.</p></div></aside></div></section>`+screenshotGallery(pictures,game.title)+gameRequirements(game)+ctx.gameNews(game)+`<section class="purchase-banner"><div>${eyebrow('Your next great escape')}<h2>Ready to jump in?</h2><p>${esc(game.title)}</p></div>${actionHTML(buy)}</section><section class="showcase-section related-games">${sectionTitle('Keep exploring','More worlds to discover.')}<div class="games-grid">${ctx.games.filter(item=>item.id!==game.id).slice(0,3).map(ctx.card).join('')}</div></section>`;
  }
  const readableSize=bytes=>bytes>=1024**3?(bytes/1024**3).toFixed(1)+' GB':Math.ceil(bytes/1024**2)+' MB';
  function latestRelease(project) {
    const all=[...(project.releases||[])].sort((a,b)=>new Date(b.date)-new Date(a.date));
    return all.find(release=>!release.prerelease)||all[0];
  }
  function downloadInfo(project) {
    const release=latestRelease(project);
    if(!release)return {release,action:project.html_url?{label:'View project & setup',url:project.html_url+'#readme'}:{label:'Explore project',url:'#overview'},assets:[],multipart:false};
    const multipart=(release.assets||[]).some(asset=>/\.z\d+$/i.test(asset.name));
    const assets=(release.assets||[]).filter(asset=>/\.(?:zip|7z|exe|msi|dmg|AppImage|tar\.gz)$/i.test(asset.name)&&!/source|backend|symbols|debug|checksum|textures|patch/i.test(asset.name));
    assets.sort((a,b)=>Number(/windows|win64|win32/i.test(b.name))-Number(/windows|win64|win32/i.test(a.name)));
    const first=assets[0];
    return {release,assets,multipart,action:first&&!multipart?{label:/windows|win64|win32/i.test(first.name)?'Download for Windows':'Download latest release',url:first.url}:{label:release.prerelease?'Download latest preview':'Download latest release',url:project.html_url&&!release.prerelease?project.html_url+'/releases/latest':release.url}};
  }
  function projectNotes(project) {
    const found=[],items=project.blocks||ctx.page(project.path)?.blocks||[];
    for(let index=0;index<items.length;index++){
      const item=items[index];
      if(/^h/.test(item.tag)&&/^(?:system requirements|important requirements|requirements and compatibility|what you need|prerequisites)$/i.test(item.text.replace(/^#+\s*/,''))){
        const lines=[];
        for(let next=index+1;next<items.length&&!/^h/.test(items[next].tag);next++)lines.push(items[next].text);
        if(lines.length)found.push({title:item.text,text:lines.join('\n')});
      }
    }
    return found.slice(0,2);
  }
  function projectRequirements(project,info) {
    const notes=projectNotes(project),platforms=unique(info.assets.map(asset=>/windows|win64|win32/i.test(asset.name)?'Windows':/appimage|linux/i.test(asset.name)?'Linux':/mac|dmg/i.test(asset.name)?'macOS':null));
    return `<section class="showcase-section requirements-section" id="requirements">${sectionTitle('Before you begin','Requirements & setup.')}<div class="project-requirements-grid"><section class="specification-card"><h3>Release compatibility</h3><dl><div><dt>Project</dt><dd>${esc(project.title)}</dd></div>${platforms.length?`<div><dt>Available builds</dt><dd>${platforms.join(' · ')}</dd></div>`:''}<div><dt>${info.release?'Release':'Availability'}</dt><dd>${esc(info.release?.title||'See project documentation')}</dd></div></dl><p>Use the setup instructions for your selected release. Where required by the project, supply your own original game data.</p>${project.html_url?ext(project.readme_url||project.html_url,'Open the setup guide'):''}</section><section class="specification-card"><h3>Published requirements</h3>${notes.length?notes.map(note=>`<div class="documented-requirements"><h4>${esc(note.title)}</h4><p>${esc(note.text)}</p></div>`).join(''):'<p>This project has not published a complete minimum/recommended hardware specification in its project notes. Check the latest release documentation for supported systems and any original-game requirements.</p>'}</section></div></section>`;
  }
  function releasePanel(project,info) {
    const release=info.release;
    const preview=(project.releases||[]).filter(r=>r.prerelease&&(!release||new Date(r.date)>new Date(release.date))).sort((a,b)=>new Date(b.date)-new Date(a.date))[0];
    const previewContent=preview?`<div class="preview-release-panel"><div><span class="release-status">LATEST PREVIEW · IN DEVELOPMENT</span><h3>${esc(preview.title)}</h3><p>${date(preview.date)} · ${esc(preview.tag)}</p>${(preview.assets||[]).some(a=>/\.z\d+$/i.test(a.name))?'<p class="multipart-note">Multi-part download: get every archive part for your platform from the preview release page.</p>':''}</div>${ext(preview.url,'Download latest preview','btn preview-download')}</div>`:'';
    return `<section class="showcase-section" id="latest-release">${sectionTitle('The latest chapter',release?'Get the latest release.':'Follow the project.')}<div class="release-download-panel"><div><div class="release-status">${release?(release.prerelease?'PREVIEW RELEASE':(preview?'LATEST STABLE RELEASE':'LATEST RELEASE')):'PROJECT IN DEVELOPMENT'}</div><h3>${esc(release?.title||project.title)}</h3>${release?`<p class="release-published">Published ${date(release.date)}${release.tag?' · '+esc(release.tag):''}</p>`:'<p>No packaged release is currently listed. Visit the project for build instructions and development progress.</p>'}${info.multipart?'<p class="multipart-note">This release is a multi-part download. Open the release page and download every archive part for your platform.</p>':''}${release?.body?`<details class="release-notes"><summary>Read the release notes</summary><div class="release-body">${esc(release.body)}</div></details>`:''}</div><div class="release-download-actions">${actionHTML(info.action)}${release?ext(release.url,'View release notes & all files'):''}${!info.multipart&&info.assets.length>1?`<div class="additional-builds"><h4>Other release files</h4>${info.assets.slice(1,5).map(asset=>ext(asset.url,asset.name+' · '+readableSize(asset.size),'build-download')).join('')}</div>`:''}${info.assets[0]&&!info.multipart?`<small>${esc(info.assets[0].name)}<br>${readableSize(info.assets[0].size)}</small>`:''}${project.html_url?ext(project.html_url,'Project on GitHub','repository-link'):''}</div></div>${previewContent}</section>`;
  }
  function project(project) {
    const info=downloadInfo(project),pictures=ctx.projectImages(project),source=project.blocks?.length?project.blocks:ctx.page(project.path)?.blocks||[];
    const notes=source.slice(0,10),more=source.slice(10);
    return hero({title:project.title,kicker:'Spacefarer Retro Remasters · '+project.category,summary:project.description,background:ctx.projectCover(project),poster:ctx.projectCover(project),wide:true,action:info.action,secondary:{url:'#screenshots',label:'See the remaster'},facts:[[info.release?.prerelease?'Latest preview':'Stable release',info.release?.tag],['Updated',date(project.pushed_at)],['Project',project.category]],back:'/bakery/',backLabel:'All retro projects'})+navigation(info.action,true)+`<section class="showcase-section" id="overview"><div class="project-overview-grid"><article class="article showcase-story">${sectionTitle('An old favourite. A new chapter.','About the project.')}<p class="project-lead">${esc(project.description||'Explore this Spacefarer project and its development history.')}</p>${ctx.blocks(notes)}${more.length?`<details class="project-documentation"><summary>Read the full project documentation</summary>${ctx.blocks(more)}</details>`:''}</article><aside class="project-at-a-glance"><img src="${official('retro-logo.png')}" alt="Spacefarer Retro Remasters" width="64" height="64"><h3>Made to be rediscovered.</h3><p>${esc(project.title)}</p>${info.release?`<div class="version-chip">${esc(info.release.tag||info.release.title)}</div>`:''}${actionHTML(info.action)}${project.html_url?ext(project.html_url+'/commits/'+(project.default_branch||'main'),'View development history'):''}${Number.isFinite(project.stargazers_count)?`<span class="project-stars">☆ ${project.stargazers_count} GitHub stars</span>`:''}</aside></div></section>`+screenshotGallery(pictures,project.title)+projectRequirements(project,info)+releasePanel(project,info)+(project.name?ctx.feed(6,project.name):'');
  }
  function familyCard(game,title,description,art) {
    return `<a class="family-card reveal" href="${game.path}"><div>${image(art,title+' official character artwork')}<span>Meet the characters ↗</span></div><h3>${esc(title)}</h3><p>${esc(description)}</p></a>`;
  }
  function studio() {
    const source=ctx.page('/vcard/')?.blocks||[],intro=source[1]?.text||'',bio=source[3]?.text||'';
    const localImages=unique([...(ctx.studioAssets.images||[]).map(item=>'/'+item.local),...Object.values(ctx.studioAssets.assets||{}).filter(Boolean).map(local=>'/'+local)]);
    const worlds=ctx.games.slice(0,6);
    return `<section class="studio-lead"><div class="studio-lead-copy"><a href="/" class="product-back">← Spacefarer</a>${eyebrow('Independent spirit. Infinite imagination.')}<h1>A little studio.<br><em>Big imagination.</em></h1><p>We’re Spacefarer. A UK game studio building new worlds, reimagining classics and bringing a little adventure to your everyday.</p><a href="/games-landing/" class="btn">Step into our worlds <span>↗</span></a><div class="studio-signature"><strong>Jake Jackson</strong><span>Director & Project Lead</span></div></div><figure class="founder-portrait">${image(official('jake-spacefarer.png'),'Jake Jackson, Spacefarer Director and Project Lead, in a Spacefarer-branded shirt','',true)}<figcaption><span>THE PERSON BEHIND THE PIXELS</span><strong>Jake Jackson</strong><small>Director & Project Lead</small></figcaption></figure></section>
    <section class="showcase-section studio-story"><div>${sectionTitle('Made by gamers. For gamers.','Building worlds.\nTelling stories.')}<p class="studio-intro">${esc(intro)}</p></div><div class="article"><h3>A note from the studio</h3><p>${esc(bio)}</p>${ctx.blocks(source.filter(block=>block.tag==='p'&&/Our Mission|worlds in the games|Spacefarer was established/.test(block.text)))}</div></section>
    <section class="showcase-section family-section">${sectionTitle('A few familiar faces','Meet the Spacefarer family.')}<p class="section-intro">Curious companions, unlikely heroes and worlds full of personality. Get to know the characters at the heart of our adventures.</p><div class="family-grid">${familyCard(ctx.games[2],'Georgie & Yolkie','One kitten. One bird. One unforgettable adventure.',ctx.cover(ctx.games[2]))}${familyCard(ctx.games[0],'Nocto & Bea','Two tiny heroes. A whole world of light to rediscover.',official('nocto-boxart.png'))}${familyCard(ctx.games[1],'The Bunnimon','Explore Pocket and discover its mysterious spirit guardians.',ctx.cover(ctx.games[1]))}</div></section>
    <section class="showcase-section studio-worlds">${sectionTitle('A window into our imagination','The worlds we create.')}<div class="studio-world-grid">${worlds.map(game=>`<a href="${game.path}"><div>${image(ctx.hero(game),game.title+' official studio artwork')}</div><h3>${esc(game.title)} <span>↗</span></h3></a>`).join('')}</div>${localImages.length?`<div class="studio-original-graphics"><h3>From the studio collection</h3><div>${localImages.map((url,index)=>`<button data-lightbox="${esc(url)}" aria-label="View studio graphic ${index+1}">${image(url,'Original Spacefarer studio graphic '+(index+1))}</button>`).join('')}</div></div>`:''}</section>
    <section class="showcase-section studio-values">${sectionTitle('The way we make games','Small team. Big ideas.')}<div class="studio-values-grid"><article><span>01</span><h3>Stories come first.</h3><p>Imaginative worlds and memorable characters are at the heart of the studio’s adventures.</p></article><article><span>02</span><h3>Play your way.</h3><p>Explore games for Nintendo Switch, Xbox and PC. Check each game’s page for its available editions.</p></article><article><span>03</span><h3>Classics have a future.</h3><p>Our Retro Remasters projects bring renewed attention to the games that shaped us.</p><a href="/bakery/" class="text-link">Explore remasters ↗</a></article></div></section>
    <section class="purchase-banner"><div>${eyebrow('Your story starts here')}<h2>Find your next adventure.</h2><p>There’s a whole collection of worlds waiting for you.</p></div><a href="/games-landing/" class="btn purchase-primary">Explore our games <span>↗</span></a></section>`;
  }
  function wire() {
    document.querySelectorAll('[data-screen-gallery]').forEach(gallery=>{
      const thumbs=[...gallery.querySelectorAll('[data-screen]')],stage=gallery.querySelector('.showcase-stage');let index=0;
      const select=next=>{index=(next+thumbs.length)%thumbs.length;const thumb=thumbs[index],img=stage.querySelector('img');img.src=thumb.dataset.screenUrl;img.alt=thumb.querySelector('img').alt;stage.dataset.lightbox=thumb.dataset.screenUrl;thumbs.forEach((item,i)=>item.setAttribute('aria-pressed',String(i===index)));gallery.querySelector('[data-screen-position]').textContent=String(index+1).padStart(2,'0')+' / '+String(thumbs.length).padStart(2,'0');};
      thumbs.forEach((thumb,i)=>thumb.onclick=()=>select(i));gallery.querySelectorAll('[data-screen-step]').forEach(button=>button.onclick=()=>select(index+Number(button.dataset.screenStep)));
    });
    const tabs=[...document.querySelectorAll('[data-spec-tab]')];tabs.forEach((tab,index)=>{tab.onclick=()=>{tabs.forEach(item=>item.setAttribute('aria-selected',String(item===tab)));document.querySelectorAll('[data-spec-panel]').forEach(panel=>panel.hidden=panel.dataset.specPanel!==tab.dataset.specTab);};tab.onkeydown=event=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(event.key)){event.preventDefault();const next=event.key==='Home'?0:event.key==='End'?tabs.length-1:(index+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;tabs[next].click();tabs[next].focus();}};});
  }
  return {game,project,studio,wire};
}
