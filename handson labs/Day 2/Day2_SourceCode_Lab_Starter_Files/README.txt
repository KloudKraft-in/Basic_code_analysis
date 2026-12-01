Day 2 starter pack - Stack Trace Analysis, Framework Configuration & Root Cause Identification
Deploy to /labfiles/src-day2 (read-only). Learners copy it:  cp -r /labfiles/src-day2 ~/src-day2

lab1-java/      orders-app source (com.retail.orders + com.retail.platform) and logs T1-T5 (real JVM traces)
lab2-dotnet/    Retail.Payments C# source (read-only analysis), logs E1-E4 (UTC), Windows event exports (IST)
lab3-spring/    orders-config-lab - Spring Boot 3.3.5, Java 17, profiles dev/staging/prod, Actuator
lab4-aspnet/    payments-config-lab - ASP.NET Core 8 (no NuGet packages), port 5080
lab5-triage/    nine incident evidence folders, decision-matrix.md, triage-template.csv
tools/          tracewalk.py, Hierarchy.java, envsources.py, aspnetcfg.py, triage_check.py

VM requirements: JDK 17+ (21 recommended), Maven 3.9 with the Spring Boot 3.3.5 dependencies pre-cached
(run "mvn -q package -DskipTests" once in lab3-spring/orders-config-lab while online), .NET 8 SDK,
Python 3.10+, curl, ss, a text editor. Ports 8080 and 5080 free.
