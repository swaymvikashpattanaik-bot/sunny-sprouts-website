/* Sunny Sprouts helper — a small rule-based assistant with basic information.
   No data leaves the browser. Edit the KNOWLEDGE list to change answers. */
(function () {
  'use strict';
  var CFG = window.SS_CONFIG || {};
  var contactLine = function () {
    var bits = ['<a href="/contact/">send an enquiry</a>'];
    if (CFG.whatsapp) bits.push('<a href="https://wa.me/' + CFG.whatsapp.replace(/\D/g, '') + '" target="_blank" rel="noopener">WhatsApp us</a>');
    if (CFG.email) bits.push('email <a href="mailto:' + CFG.email + '">' + CFG.email + '</a>');
    return bits.join(', ').replace(/, ([^,]*)$/, ' or $1');
  };

  var KNOWLEDGE = [
    { id: 'hello', k: ['hi', 'hello', 'hey', 'namaste', 'good morning', 'good afternoon', 'g\'day'],
      a: function () { return 'Hello! I can help with our workshops, school consultancy, how sessions run and how to get a proposal. What would you like to know?'; } },
    { id: 'about', k: ['who are you', 'about you', 'about us', 'about sunny sprouts', 'what is sunny sprouts', 'what do you do', 'company'],
      a: function () { return 'Sunny Sprouts is an early childhood professional development and school consultancy. We support preschool leaders and educators working with children aged 3–6 through practical workshops, coaching and school improvement support, drawing on Australian practice and adapted to local contexts. <a href="/about/">More about us</a>.'; } },
    { id: 'workshops', k: ['workshop', 'workshops', 'training', 'course', 'courses', 'topics', 'pd', 'professional development', 'catalogue'],
      a: function () { return 'We have a catalogue of 20 workshops across five areas. Our featured workshops are:<ul><li><a href="/professional-development/social-development-workshop/">PD01 Understanding Children’s Social Development</a></li><li><a href="/professional-development/emotional-regulation-co-regulation-workshop/">PD02 Emotional Regulation and Co-regulation</a></li><li><a href="/professional-development/attachment-relational-security-workshop/">PD03 Attachment and Relational Security</a></li></ul><a href="/professional-development/">Browse all 20 workshops</a>.'; } },
    { id: 'pd01', k: ['social', 'friendship', 'peer', 'pd01', 'social skills'],
      a: function () { return '<strong>PD01 Understanding Children’s Social Development</strong> helps educators support social competence, participation and peer play in ages 3–6. <a href="/professional-development/social-development-workshop/">See the workshop</a>.'; } },
    { id: 'pd02', k: ['emotion', 'emotional', 'regulation', 'co-regulation', 'coregulation', 'meltdown', 'tantrum', 'big feelings', 'pd02', 'behaviour', 'behavior'],
      a: function () { return '<strong>PD02 Emotional Intelligence, Emotional Regulation and Co-regulation</strong> shows educators how to stay calm alongside children, name feelings and build self-regulation over time. <a href="/professional-development/emotional-regulation-co-regulation-workshop/">See the workshop</a>.'; } },
    { id: 'pd03', k: ['attachment', 'secure', 'relationship', 'relationships', 'transition', 'separation', 'settling', 'pd03'],
      a: function () { return '<strong>PD03 Attachment and Relational Security</strong> focuses on trust, secure relationships and gentle transitions such as drop-off and settling in. <a href="/professional-development/attachment-relational-security-workshop/">See the workshop</a>.'; } },
    { id: 'duration', k: ['how long', 'duration', 'hours', 'minutes', 'length', 'time'],
      a: function () { return 'Most workshops run for <strong>60–90 minutes</strong>. Longer programs combine several workshops with follow-up reflection and coaching, scheduled to suit your school.'; } },
    { id: 'format', k: ['online', 'in person', 'in-person', 'hybrid', 'zoom', 'virtual', 'onsite', 'on-site', 'format', 'delivery', 'visit'],
      a: function () { return 'Workshops can be delivered <strong>online, in person or hybrid</strong>. Tell us your preference in the enquiry form and we’ll include it in your proposal.'; } },
    { id: 'where', k: ['where', 'country', 'countries', 'india', 'australia', 'uk', 'united kingdom', 'us', 'usa', 'america', 'city', 'location', 'international'],
      a: function () { return 'Our work began with India’s early learning community, and we work with schools internationally, including Australia, the UK and the US. Online sessions make it easy to work across time zones.'; } },
    { id: 'price', k: ['price', 'pricing', 'cost', 'fee', 'fees', 'charges', 'how much', 'budget', 'quote', 'rate'],
      a: function () { return 'Every school’s needs are different, so we prepare a <strong>tailored quote</strong> rather than fixed prices. It depends on the number of educators, the format and how much follow-up support you want. <a href="/contact/">Request a quote</a>.'; } },
    { id: 'consult', k: ['consultancy', 'consulting', 'consultant', 'package', 'packages', 'school improvement', 'observation', 'coaching', 'mentoring', 'curriculum', 'partnership'],
      a: function () { return 'Beyond workshops, we offer school consultancy: needs assessment, classroom observation (with permission), coaching, curriculum support and quality improvement. Packages range from a single workshop to a full School Transformation Partnership. <a href="/school-consultancy/">See consultancy and packages</a>.'; } },
    { id: 'framework', k: ['eylf', 'veyldf', 'ncf', 'ncf-fs', 'eyfs', 'framework', 'curriculum framework', 'nep', 'naeyc', 'accredited', 'accreditation', 'endorsed'],
      a: function () { return 'Our approach is <em>informed by</em> frameworks including Australia’s EYLF V2.0 and VEYLDF and India’s NCF-FS, and each workshop shows links to the UK EYFS and US guidance. We’re not endorsed or accredited by these bodies. We simply use them to keep practice relevant. <a href="/our-philosophy/">Our philosophy</a>.'; } },
    { id: 'cert', k: ['certificate', 'certification', 'cpd hours', 'credit', 'qualification', 'diploma'],
      a: function () { return 'We’re a professional development provider, not a qualification provider. If you need participation records for your team, mention it in your enquiry and we’ll confirm what we can provide in your proposal.'; } },
    { id: 'age', k: ['age', 'ages', 'toddler', 'preschool', 'kindergarten', 'nursery', 'pre-k', 'prek', '3-6', 'early years'],
      a: function () { return 'Our work focuses on educators of children aged <strong>3 to 6</strong>, in preschools, kindergartens, nurseries and early years settings.'; } },
    { id: 'who', k: ['founder', 'founders', 'who runs', 'team', 'facilitator', 'trainer', 'qualified', 'experience'],
      a: function () { return 'Sunny Sprouts was founded by early childhood educators with Australian teaching experience, including a Graduate Diploma in Early Childhood Education from Victoria University. <a href="/about/">Meet the founders</a>.'; } },
    { id: 'child', k: ['child data', 'children photos', 'photos of children', 'privacy', 'data', 'gdpr', 'safeguarding'],
      a: function () { return 'We never ask for identifiable information about children through this website. You can read how we handle enquiry data in our <a href="/privacy-policy/">Privacy Policy</a>.'; } },
    { id: 'book', k: ['book', 'booking', 'enquire', 'enquiry', 'inquiry', 'contact', 'talk', 'call', 'human', 'person', 'speak', 'email', 'phone', 'whatsapp', 'proposal', 'meeting'],
      a: function () { return 'The quickest way is to tell us about your school. You can ' + contactLine() + '. We’ll reply with a tailored proposal.'; } },
    { id: 'resources', k: ['article', 'articles', 'blog', 'resources', 'reading', 'free', 'download'],
      a: function () { return 'Our <a href="/resources/">Knowledge Hub</a> shares practical, evidence-informed articles for educators, starting with <a href="/resources/co-regulation-in-early-childhood/">why emotional regulation begins with co-regulation</a>.'; } },
    { id: 'thanks', k: ['thanks', 'thank you', 'thankyou', 'cheers', 'great', 'bye', 'ok', 'okay'],
      a: function () { return 'You’re welcome! If anything else comes up, I’m here. Or <a href="/contact/">talk to our team</a>.'; } }
  ];
  var QUICK = [['Our workshops', 'workshops'], ['Pricing', 'how much does it cost'], ['Online or in person?', 'online or in person'], ['School consultancy', 'consultancy'], ['Talk to a person', 'contact']];

  function score(text, entry) {
    var t = ' ' + text.toLowerCase().replace(/[^a-z0-9\-' ]+/g, ' ') + ' ', s = 0;
    entry.k.forEach(function (k) { if (t.indexOf(' ' + k + ' ') > -1 || (k.length > 4 && t.indexOf(k) > -1)) s += k.split(' ').length + 1; });
    return s;
  }
  function answer(text) {
    var best = null, bs = 0;
    KNOWLEDGE.forEach(function (e) { var s = score(text, e); if (s > bs) { bs = s; best = e; } });
    if (best) return best.a();
    return 'I’m a simple assistant with basic information, so I may not have that answer. Our team will gladly help: ' + contactLine() + '.';
  }

  // build UI
  var launch = document.createElement('button');
  launch.className = 'chat-launch'; launch.type = 'button';
  launch.setAttribute('aria-label', 'Open chat with the Sunny Sprouts helper'); launch.setAttribute('aria-expanded', 'false'); launch.setAttribute('aria-controls', 'ss-chat');
  launch.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.6A8 8 0 1 1 21 12z"/><path d="M12 15.5v-5"/><path d="M12 11.5c-1.6 0-2.8-1-3-2.6 1.6-.3 2.9.6 3 2.6zM12 10.5c.2-1.8 1.5-2.8 3.2-2.6-.1 1.7-1.4 2.7-3.2 2.6z" fill="currentColor"/></svg><span class="ping" aria-hidden="true"></span>';
  var box = document.createElement('section');
  box.className = 'chat'; box.id = 'ss-chat'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Sunny Sprouts helper');
  box.innerHTML =
    '<div class="chat-head"><img src="/assets/img/logo-icon.svg" alt="" width="38" height="38"><div><strong>Sunny Sprouts helper</strong><span>Basic info · replies instantly</span></div><button type="button" aria-label="Close chat">×</button></div>' +
    '<div class="chat-body" aria-live="polite"></div><div class="quick"></div>' +
    '<form class="chat-input"><label class="sr-only" for="ss-chat-in">Type your question</label><input id="ss-chat-in" autocomplete="off" placeholder="Ask about workshops, pricing, formats…" maxlength="300"><button type="submit" aria-label="Send"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></form>' +
    '<div class="chat-foot">Automated assistant with general information only. For your school’s needs, talk to our team.</div>';
  document.body.appendChild(launch); document.body.appendChild(box);
  var body = box.querySelector('.chat-body'), quick = box.querySelector('.quick'), form = box.querySelector('form'), input = box.querySelector('input');

  function add(html, who) { var m = document.createElement('div'); m.className = 'msg ' + who; if (who === 'user') m.textContent = html; else m.innerHTML = html; body.appendChild(m); body.scrollTop = body.scrollHeight; }
  function reply(text) {
    var t = document.createElement('div'); t.className = 'msg bot typing'; t.innerHTML = '<span></span><span></span><span></span>'; body.appendChild(t); body.scrollTop = body.scrollHeight;
    setTimeout(function () { t.remove(); add(answer(text), 'bot'); }, 520);
  }
  QUICK.forEach(function (q) { var b = document.createElement('button'); b.type = 'button'; b.textContent = q[0]; b.addEventListener('click', function () { add(q[0], 'user'); reply(q[1]); }); quick.appendChild(b); });
  var started = false;
  function open() {
    box.classList.add('open'); launch.setAttribute('aria-expanded', 'true');
    var p = launch.querySelector('.ping'); if (p) p.remove();
    if (!started) { started = true; add('Hi there 👋 I’m the Sunny Sprouts helper. I can answer basic questions about our workshops and school support.', 'bot'); }
    setTimeout(function () { input.focus(); }, 200);
  }
  function close() { box.classList.remove('open'); launch.setAttribute('aria-expanded', 'false'); launch.focus(); }
  launch.addEventListener('click', function () { box.classList.contains('open') ? close() : open(); });
  box.querySelector('.chat-head button').addEventListener('click', close);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box.classList.contains('open')) close(); });
  form.addEventListener('submit', function (e) { e.preventDefault(); var v = input.value.trim(); if (!v) return; add(v, 'user'); input.value = ''; reply(v); });
  document.querySelectorAll('[data-open-chat]').forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); open(); }); });
})();
