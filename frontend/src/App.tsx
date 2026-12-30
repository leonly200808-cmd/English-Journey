const destinations = ["首页", "学习", "成长", "我的"];

export default function App() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <span className="brand-mark" aria-hidden="true">EJ</span>
        <span className="brand-name">English Journey</span>
      </header>

      <main className="welcome">
        <p className="eyebrow">YOUR ENGLISH JOURNEY</p>
        <h1>让英语，慢慢成为生活的一部分。</h1>
        <p className="intro">
          这里是全新的学习旅程。我们会先建立安全可靠的学习者账户，
          再逐步加入诊断、情境学习与成长记录。
        </p>
        <section className="foundation-card" aria-labelledby="foundation-title">
          <span className="status-dot" aria-hidden="true" />
          <div>
            <h2 id="foundation-title">学习空间正在搭建</h2>
            <p>当前版本是开发基础框架，尚未开放注册或学习功能。</p>
          </div>
        </section>
      </main>

      <nav className="bottom-nav" aria-label="主导航">
        {destinations.map((destination, index) => (
          <span
            className={index === 0 ? "nav-item nav-item-active" : "nav-item"}
            aria-current={index === 0 ? "page" : undefined}
            key={destination}
          >
            {destination}
          </span>
        ))}
      </nav>
    </div>
  );
}
